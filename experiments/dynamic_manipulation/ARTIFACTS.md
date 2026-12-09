# DOMINO Level 1 rollout artifacts

These artifacts come from 75 closed-loop simulation episodes on one RTX 5060 Ti 16 GB. Both runs used Aloha-AgileX, `demo_clean_dynamic`, dynamic level 1, coefficient 0.1 and `unseen` instructions. The five tasks come from the paper’s dynamics-level experiment. Upstream base revision `9c94f2d3a700fff3b65f041df4038d497139ed1f` was used with local inference adapters and an evaluator option for the fixed episode count. [DOMINO source](https://github.com/H-EmbodVis/DOMINO/tree/9c94f2d3a700fff3b65f041df4038d497139ed1f) · [Paper v3](https://arxiv.org/abs/2603.15620v3)

| Local run | Checkpoint | Episodes per task | Successes | Mean manipulation score |
| --- | --- | ---: | ---: | ---: |
| PUMA, 2026-12-04 | Author release retrained on DOMINO | 5 | 8/25 | 52.77 |
| RDT-1B, 2026-12-07 | Official multi-robot pretraining checkpoint evaluated zero-shot on DOMINO | 10 | 0/50 | 0.00 |

PUMA used BF16 attention on CUDA, four historical optical-flow inputs and 16-step action chunks. RDT-1B used BF16 on CUDA for the policy and SigLIP, BF16 T5-XXL on CPU and the default 64-step action chunks. All 50 RDT-1B episodes received the simulator's `out_of_bounds` code for the moving object. [PUMA checkpoint](https://huggingface.co/H-EmbodVis/PUMA/tree/176f2029e4f66aff4ae39bb6b020408cbc695e2b) · [RDT-1B checkpoint](https://huggingface.co/robotics-diffusion-transformer/rdt-1b/tree/eb09036cc64ca4945051acbd1bd581d30a1d7711) · [Checkpoint hashes](data/checkpoints.json)

The local manifests were screened independently. All 25 PUMA task–seed pairs also occur among the 50 RDT-1B episodes. The local counts over the shared seed IDs are 8/25 and 0/25, respectively. Seed IDs identify scene candidates. The saved motion parameters and exact language prompts belong to each run. Table 16 used 100 episodes per task and DOMINO-fine-tuned RDT-1. The PUMA release was retrained after the paper run. [Paper Table 16](https://arxiv.org/pdf/2603.15620v3#page=37) · [Author statement](https://github.com/H-EmbodVis/DOMINO/issues/9) · [PUMA release log](https://huggingface.co/H-EmbodVis/PUMA/blob/176f2029e4f66aff4ae39bb6b020408cbc695e2b/log/log.csv)

## Files

- The episode tables extract selected fields from each suite's `results/<task>/_episodes_detail.json`. The source suite IDs are `puma_v3_fig4_level1_5` and `rdt_1b_level1_10`. Each row has the task, one-based episode ID, seed, binary success, control steps and limit, route completion, manipulation score, penalty factor and failure code. An empty failure code marks success. `step_limit` marks failed episodes with no recorded code that reached the step limit. `unrecorded` marks other failures without a code. [PUMA episodes](data/puma-episodes.csv) · [RDT-1B episodes](data/rdt-1b-episodes.csv)
- The comparison table recomputes each local rate and mean from the episode rows and reconciles them with the corresponding `_metrics.json`. It includes paper Table 16 values and the author's PUMA release-log values for reference. The chart shows local runs only. [Table](data/task-comparison.csv) · [Chart](figures/local-results.png)
- The sanitized manifest summaries retain the benchmark settings and the accepted and rejected candidate seeds. [Manifest summaries](data/manifests.json)
- Four original H.264 MP4s show the first recorded episode, seed 100000, for the bottle and plate tasks in each suite. The clips contain the 320 × 240 head-camera stream at 10 fps. Each exported file is byte-for-byte identical to its source video and was decoded in full. The index lists source episode identifiers, outcomes, frame counts and SHA-256 hashes. [Video index](media/rollouts.csv) · [Frame comparison](figures/rollout-frames.jpg)
- The full archives contain all original MP4s in task folders, named by episode seed. Archive counts match the per-episode CSVs and every archived file passed a ZIP integrity check. [PUMA 25 rollouts](media/puma-all-rollouts.zip) · [RDT-1B 50 rollouts](media/rdt-1b-all-rollouts.zip)
