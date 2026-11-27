"""Replay one successful official ManiSkill demonstration with CPU rendering."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import gymnasium as gym
import h5py
import mani_skill.envs

from mani_skill.trajectory.utils import index_dict
from mani_skill.utils.visualization.misc import images_to_video
from mani_skill.utils.wrappers.flatten import FlattenActionSpaceWrapper
from mani_skill.utils.wrappers.record import RecordEpisode


class RestoreInitialState(gym.Wrapper):
    def __init__(self, env, initial_state):
        super().__init__(env)
        self.initial_state = initial_state

    def reset(self, *, seed=None, options=None):
        _, info = self.env.reset(seed=seed, options=options)
        base_env = self.unwrapped
        base_env.set_state_dict(self.initial_state)
        info.update(base_env.get_info())
        return base_env.get_obs(info), info


def make_env(env_info):
    kwargs = dict(env_info["env_kwargs"])
    kwargs.update(
        num_envs=1,
        sim_backend="cpu",
        render_backend="cpu",
        render_mode="rgb_array",
        obs_mode="state",
        reward_mode="sparse",
        human_render_camera_configs=dict(shader_pack="minimal", width=512, height=384),
    )
    env = gym.make(env_info["env_id"], **kwargs)
    if isinstance(env.action_space, gym.spaces.Dict):
        env = FlattenActionSpaceWrapper(env)
    return env


def replay_actions(env, trajectory, reset_kwargs, output, source_desc):
    initial_state = index_dict(trajectory["env_states"], 0)
    env = RestoreInitialState(env, initial_state)
    recording = RecordEpisode(
        env,
        output,
        trajectory_name="trajectory",
        save_on_reset=False,
        record_reward=False,
        video_fps=env.unwrapped.control_freq,
        source_type="replay",
        source_desc=source_desc,
    )
    try:
        recording.reset(**reset_kwargs)
        for action in trajectory["actions"]:
            _, _, _, _, info = recording.step(action)
            if info["success"].item():
                recording.flush_trajectory()
                recording.flush_video(name="episode")
                return
        raise RuntimeError("The recorded actions did not solve the task on CPU.")
    finally:
        recording.close()


def replay_states(env, trajectory, reset_kwargs, output, metadata, episode):
    env.reset(**reset_kwargs)
    base_env = env.unwrapped
    states = trajectory["env_states"]
    frames = []
    for step in range(len(trajectory["actions"]) + 1):
        base_env.set_state_dict(index_dict(states, step))
        frames.append(env.render()[0].cpu().numpy())
    if not base_env.evaluate()["success"].item():
        raise RuntimeError("The recorded final state does not pass the task evaluator.")

    with h5py.File(output / "trajectory.h5", "w") as destination:
        trajectory.file.copy(trajectory, destination, name="traj_0")
    metadata["episodes"] = [dict(episode, episode_id=0)]
    (output / "trajectory.json").write_text(json.dumps(metadata, indent=2) + "\n")
    images_to_video(frames, str(output), "episode", fps=base_env.control_freq)


def main(args):
    if args.output.exists() or args.output.is_symlink():
        raise FileExistsError(f"Output directory already exists: {args.output}")
    source_metadata = json.loads(args.source.with_suffix(".json").read_text())
    episode = next(
        episode
        for episode in source_metadata["episodes"]
        if episode["episode_id"] == args.episode
    )
    if not episode["success"]:
        raise ValueError(f"Official episode {args.episode} was unsuccessful.")
    reset_kwargs = dict(episode["reset_kwargs"], seed=episode["episode_seed"])
    env_info = source_metadata["env_info"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    env = make_env(env_info)
    replay_info = dict(
        method=args.method,
        source_task=env_info["env_id"],
        source_filename=args.source.name,
        source_episode=args.episode,
        source_sim_backend=env_info["env_kwargs"]["sim_backend"],
        replay_sim_backend="physx_cpu",
        replay_render_backend="sapien_cpu",
        success=True,
    )
    source_desc = (
        f"Official ManiSkill {env_info['env_id']} demonstration "
        f"{args.source.name}, episode {args.episode}. Replayed using {args.method}."
    )
    try:
        with TemporaryDirectory(prefix=f".{args.output.name}-", dir=args.output.parent) as staging:
            output = Path(staging)
            with h5py.File(args.source, "r") as source:
                trajectory = source[f"traj_{args.episode}"]
                if not trajectory["success"][-1]:
                    raise ValueError(f"Official H5 episode {args.episode} was unsuccessful.")
                if args.method == "actions":
                    replay_actions(env, trajectory, reset_kwargs, output, source_desc)
                else:
                    replay_states(env, trajectory, reset_kwargs, output, source_metadata, episode)
            metadata_path = output / "trajectory.json"
            metadata = json.loads(metadata_path.read_text())
            metadata["replay"] = replay_info
            metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
            output.rename(args.output)
            print(f"{env_info['env_id']}: {args.method} replay succeeded.")
    finally:
        if args.method == "states":
            env.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Official H5 with its sibling JSON")
    parser.add_argument("--episode", type=int, required=True, help="Official episode ID")
    parser.add_argument("--method", choices=("actions", "states"), default="actions")
    parser.add_argument("--output", type=Path, required=True, help="New directory for the replay artifacts")
    main(parser.parse_args())
