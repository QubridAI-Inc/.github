<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/QubridAI-Inc/.github/main/profile/qubrid-dark.png">
  <img src="https://raw.githubusercontent.com/QubridAI-Inc/.github/main/profile/qubrid-light.png" alt="Qubrid AI" width="320">
</picture>

### One API for open and frontier AI models, and the NVIDIA GPU servers to run your own

[Website](https://www.qubrid.com) · [Models](https://www.qubrid.com/models) · [Docs](https://www.qubrid.com/docs) · [Pricing](https://www.qubrid.com/pricing) · [Get an API key](https://www.qubrid.com/console)

</div>

## Start in two minutes

Qubrid's API works with the OpenAI SDK. Change the base URL and the key, and keep your code.

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.qubrid.com/api/v1",
    api_key=os.environ["QUBRID_API_KEY"],
)

reply = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{"role": "user", "content": "Write a haiku about GPUs."}],
)
print(reply.choices[0].message.content)
```

Usage is prepaid, from $5, with no subscription and no fee when credits are added. A new account gets 20 free calls, once and with no card, on GPT-OSS 120B, NVIDIA Nemotron 3.5 Lightning, Nemotron 3.5 Content Safety and BGE Large EN v1.5. Every other model needs credits. In India, a top-up, from ₹199 by UPI, also brings 200 free calls a day for 30 days on GPT-OSS 120B, Nemotron 3.5 Lightning, Nemotron 3.5 Content Safety and BGE Large EN v1.5.

## Popular models

| Model | Made by | Context | Input / output per 1M tokens | Model ID |
|---|---|---|---|---|
| [NVIDIA Nemotron 3.5 Lightning](https://www.qubrid.com/models/nemotron-3.5-lightning) (20 free calls) | NVIDIA | 256K | $0.03 / $0.12 | `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16` |
| [GPT-OSS 120B](https://www.qubrid.com/models/gpt-oss-120b) (20 free calls) | OpenAI | 128K | $0.025 / $0.14 | `openai/gpt-oss-120b` |
| [Qwen4 35B A3B](https://www.qubrid.com/models/qwen4-35b-a3b) | Qwen | 1M | $0.08 / $0.45 | `qwen4-35b-a3b-sg` |
| [MiniMax M4](https://www.qubrid.com/models/minimax-m4) | MiniMax | 1M | $1.00 / $3.88 | `MiniMax-M4` |
| [Amazon Ergo 1.0](https://www.qubrid.com/models/amazon-ergo-1.0) | Amazon | 1M | $1.50 / $4.15 | `amazon-ergo-1.0` |
| [GLM 5.4](https://www.qubrid.com/models/glm-5.4) | Z.ai | 1M | $1.75 / $5.50 | `glm-5.4-sg` |
| [Kimi K3.1 Pro](https://www.qubrid.com/models/kimi-k3.1-pro) | Moonshot AI | 1M | $2.30 / $12.02 | `kimi-k3.1-pro` |
| [DeepSeek V4.1 Flash](https://www.qubrid.com/models/deepseek-v4.1-flash) | DeepSeek | 1M | $0.36 / $1.42 | `deepseek-v4.1-flash` |

[See all 68 current models from 11 makers](https://github.com/QubridAI-Inc/qubrid-cookbook/blob/main/MODELS.md)

## Code to copy

The [Qubrid Cookbook](https://github.com/QubridAI-Inc/qubrid-cookbook) has short, complete examples: chat, streaming, tool calling, JSON output, RAG, embeddings and images.

## Explore

- [Pricing](https://www.qubrid.com/pricing): today's price of every model and GPU server
- [NVIDIA B300 servers](https://www.qubrid.com/nvidia-b300-server): price to buy or rent, lead times and what runs on one
- [NVIDIA B200 servers](https://www.qubrid.com/nvidia-b200-server): price to buy or rent, lead times and what runs on one
- [NVIDIA H200 servers](https://www.qubrid.com/nvidia-h200-server): price to buy or rent, lead times and what runs on one
- [NVIDIA RTX PRO 6000 servers](https://www.qubrid.com/nvidia-rtx-pro-6000-server): price to buy or rent, lead times and what runs on one
- [Bare metal GPU servers](https://www.qubrid.com/bare-metal-gpu-servers): whole NVIDIA servers of 8 GPUs to rent on a contract
- [Private LLM](https://www.qubrid.com/private-llm): which open models run on which server, and what it costs
- [For developers in India](https://www.qubrid.com/india): pay by UPI in rupees, with free calls every day
- [About Qubrid](https://www.qubrid.com/about)

## New on the blog

- [Muse Glimmer Pricing: API Cost per 1M Tokens](https://www.qubrid.com/blog/muse-glimmer-pricing-api-cost-per-1m-tokens)
- [GLM-5.3-Flash: Benchmarks, API Pricing, and the Complete Developer Guide](https://www.qubrid.com/blog/glm-53-flash-benchmarks-api-pricing-and-the-complete-developer-guide)
- [Qwen3.8-27B Benchmarks: Official and Independent Results](https://www.qubrid.com/blog/qwen38-27b-benchmarks-official-and-independent-results)
- [GLM-5.3 API Is Now Live on Qubrid AI: Benchmarks, Architecture, Pricing, and How to Call It](https://www.qubrid.com/blog/glm-5-3-api-now-live-on-qubrid-ai)

Questions? [Discord](https://discord.com/invite/Btsqxa6ZnQ) · [X](https://x.com/Qubrid_AI) · [Contact us](https://www.qubrid.com/contact)
