#!/usr/bin/env python3
"""AGENTE/OS — ajuste fino LoRA local do modelo do agente (roda dentro do venv criado por 'agenteos-finetune preparar').
Entrada: arquivos JSONL no formato {"messages":[{"role":"user",...},{"role":"assistant",...}]}
Saída: modelo mesclado em formato Hugging Face (depois convertido para GGUF pelo agenteos-finetune)."""
import argparse, glob, json, os, torch
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig
from trl import SFTTrainer, SFTConfig

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True); ap.add_argument("--dados", required=True); ap.add_argument("--saida", required=True)
ap.add_argument("--epocas", type=float, default=2); ap.add_argument("--rank", type=int, default=16)
a = ap.parse_args()
linhas = []
for f in sorted(glob.glob(os.path.join(a.dados, "*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        try: linhas.append(json.loads(l))
        except Exception: pass
if len(linhas) < 20: raise SystemExit(f"poucos exemplos ({len(linhas)}); use o agente mais um pouco ou adicione dataset_extra.jsonl")
gpu = torch.cuda.is_available()
tok = AutoTokenizer.from_pretrained(a.base)
model = AutoModelForCausalLM.from_pretrained(a.base, torch_dtype=torch.bfloat16 if gpu else torch.float32)
cfg = SFTConfig(output_dir=a.saida + "-ckpt", num_train_epochs=a.epocas, per_device_train_batch_size=1,
                gradient_accumulation_steps=8, learning_rate=2e-4, logging_steps=5, save_strategy="no",
                bf16=gpu, use_cpu=not gpu, max_length=1024, report_to=[])
lora = LoraConfig(r=a.rank, lora_alpha=a.rank * 2, lora_dropout=0.05, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
tr = SFTTrainer(model=model, args=cfg, train_dataset=Dataset.from_list(linhas), processing_class=tok, peft_config=lora)
tr.train()
merged = tr.model.merge_and_unload(); merged.save_pretrained(a.saida); tok.save_pretrained(a.saida)
print("OK", a.saida)
