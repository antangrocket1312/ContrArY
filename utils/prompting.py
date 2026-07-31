import pandas as pd
import time
from pathlib import Path
import random
import re
from tqdm import tqdm
import os
PROMPT_DIR = os.path.join(os.path.dirname(__file__), "../prompt")


def get_prompt(name):
    with open(os.path.join(PROMPT_DIR, name + ".txt")) as f:
        return "".join([line for line in f])

def get_completion(client, prompt, model, max_tokens=1500):
    messages = [{"role": "user", "content": prompt}]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0, # this is the degree of randomness of the model's output
    )
    return response.choices[0].message.content

