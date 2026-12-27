"""Run an open model on this laptop: a list of chats in, a list of replies out.

Apple silicon only, through mlx-lm (python/requirements.txt). The posts and the checks never
import this file; they read what it wrote to cache/.
"""

from __future__ import annotations

import os
import time

import mlx.core as mx
from mlx_lm import batch_generate, load
from mlx_lm.models.cache import make_prompt_cache
from mlx_lm.sample_utils import make_sampler

# A folder with a downloaded copy can stand in for the name on Hugging Face.
SMALL = os.environ.get("EVALS_SMALL", "mlx-community/Qwen3-4B-Instruct-2507-4bit")
LARGE = os.environ.get("EVALS_LARGE", "mlx-community/Qwen3.5-9B-MLX-4bit")


class Model:
    def __init__(self, name: str) -> None:
        self.name = name
        self.model, self.tok = load(name)

    def tokens(self, messages: list[dict], tools: list | None) -> list[int]:
        return list(
            self.tok.apply_chat_template(
                messages,
                tools=tools,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=False,
                enable_thinking=False,
            )
        )

    def chat(
        self,
        chats: list[list[dict]],
        tools: list | None = None,
        temp: float = 0.0,
        seed: int = 0,
        max_tokens: int = 400,
        batch: int = 8,
    ) -> list[str]:
        """One reply per chat. The part that all chats share is read once."""
        mx.random.seed(seed)
        prompts = [self.tokens(c, tools) for c in chats]
        shared = 0
        if len(prompts) > 1:
            shortest = min(map(len, prompts)) - 1
            while shared < shortest and all(
                p[shared] == prompts[0][shared] for p in prompts
            ):
                shared += 1
        caches = None
        if shared > 200:
            cache = make_prompt_cache(self.model)
            for i in range(0, shared, 512):
                self.model(
                    mx.array(prompts[0][i : min(i + 512, shared)])[None], cache=cache
                )
                mx.eval([c.state for c in cache])
            caches = [cache] * len(prompts)
            prompts = [p[shared:] for p in prompts]
        start = time.time()
        out = batch_generate(
            self.model,
            self.tok,
            prompts,
            prompt_caches=caches,
            max_tokens=max_tokens,
            sampler=make_sampler(temp=temp, top_p=0.95)
            if temp
            else make_sampler(temp=0.0),
            completion_batch_size=batch,
            prefill_batch_size=batch,
        )
        print(
            f"  {len(chats)} replies in {time.time() - start:.0f} s (shared prefix {shared} tokens)",
            flush=True,
        )
        return [t.strip() for t in out.texts]
