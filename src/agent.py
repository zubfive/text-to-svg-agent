"""
Core agent loop for the Text-to-SVG drawing agent.
Takes a text prompt, generates SVG code using the fine-tuned model.
"""

import re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel


SYSTEM_PROMPT = """You are an SVG drawing agent. When the user describes something to draw,
respond with valid SVG code that depicts it. Output ONLY the SVG code, nothing else."""


class SVGAgent:
    def __init__(self, base_model_id: str, adapter_path: str, device: str = "auto"):
        """Load the fine-tuned model."""
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(adapter_path)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_id,
            quantization_config=bnb_config,
            device_map=device,
            torch_dtype=torch.bfloat16,
        )
        self.model = PeftModel.from_pretrained(base_model, adapter_path)
        self.model.eval()

    def _build_prompt(self, user_input: str) -> str:
        return (
            f"<start_of_turn>system\n{SYSTEM_PROMPT}<end_of_turn>\n"
            f"<start_of_turn>user\n{user_input}<end_of_turn>\n"
            f"<start_of_turn>model\n"
        )

    def _extract_svg(self, raw_output: str) -> str | None:
        """Extract SVG code from model output."""
        response = raw_output.split("<start_of_turn>model\n")[-1].split("<end_of_turn>")[0]
        match = re.search(r"(<svg[\s\S]*?</svg>)", response, re.IGNORECASE)
        if match:
            return match.group(1)
        return None

    def _is_valid_svg(self, svg: str) -> bool:
        """Basic SVG validation."""
        return (
            svg.strip().startswith("<svg")
            and "</svg>" in svg
            and "viewBox" in svg or "width" in svg
        )

    def draw(self, prompt: str, max_retries: int = 3, temperature: float = 0.7) -> str:
        """Generate SVG from a text prompt. Retries on invalid output."""
        full_prompt = self._build_prompt(prompt)
        inputs = self.tokenizer(full_prompt, return_tensors="pt").to(self.model.device)

        for attempt in range(max_retries):
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=2048,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.9,
                )

            raw = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            svg = self._extract_svg(raw)

            if svg and self._is_valid_svg(svg):
                return svg

            print(f"Attempt {attempt + 1}/{max_retries}: invalid SVG, retrying...")
            temperature += 0.1  # slightly increase randomness on retry

        raise ValueError(f"Failed to generate valid SVG after {max_retries} attempts")


def run_cli(agent: SVGAgent):
    """Simple CLI loop."""
    print("=" * 50)
    print("  Text-to-SVG Drawing Agent")
    print("  Type a description to draw, or 'quit' to exit")
    print("=" * 50)

    while True:
        prompt = input("\nDraw> ").strip()
        if prompt.lower() in ("quit", "exit", "q"):
            break
        if not prompt:
            continue

        try:
            svg = agent.draw(prompt)
            print(f"\nGenerated SVG ({len(svg)} chars):")
            print(svg[:200] + "..." if len(svg) > 200 else svg)

            filename = f"outputs/{prompt.replace(' ', '_')[:30]}.svg"
            with open(filename, "w") as f:
                f.write(svg)
            print(f"Saved to: {filename}")
        except ValueError as e:
            print(f"Error: {e}")
