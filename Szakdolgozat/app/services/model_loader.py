import os
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ADAPTER_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "models", "finance_lora_adapter"))

print("🔄 Adapter path:", ADAPTER_PATH)
print("🔄 Files:", os.listdir(ADAPTER_PATH))


torch.set_num_threads(4)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

print("🔄 Loading base model...")
base_model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True,
    device_map="cpu"
)

print("🔄 Loading LoRA adapter...")
model = PeftModel.from_pretrained(base_model, ADAPTER_PATH)
model.eval()

def generate_reply(prompt: str):
    
    prompt = prompt[-1200:]

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=160,          
            do_sample=False,             
            temperature=0.3,             
            top_p=0.9,
            pad_token_id=tokenizer.eos_token_id
        )

    generated_tokens = outputs[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()
