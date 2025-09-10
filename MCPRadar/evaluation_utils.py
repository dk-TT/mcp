import json
import dspy
from typing import List, Tuple, Optional
from MCPRadar.program_utils import call_lm, ProcessManager
import MCPRadar.constants as constants
import logging
import re
import string
import warnings

import numpy as np


EVALUATE_PROMPT = """对于以下问题：{question}

请判断预测答案是否回答正确，回答对关键信息就算正确:

预测答案: {prediction}
正确答案: {ground_truth}

只需要返回True或False。"""

def evaluate_final_answer(
            question: str,
            ground_truth: str,
            prediction: str,
            manager: ProcessManager,
            logger: logging.Logger,
            ) -> bool: # Modified return type to bool
    prompt = EVALUATE_PROMPT.format(question=question, prediction=prediction, ground_truth=ground_truth)
    messages = [
        {
            constants.ROLE: constants.USER,
            constants.CONTENT: prompt
        }
    ]
    logger.info(f"开始评测final answer")
    logger.info(f"question: {question}")
    logger.info(f"ground_truth: {ground_truth}")
    logger.info(f"prediction: {prediction}")

    # Create a temporary manager for the judge model
    judge_manager = ProcessManager(
        id=f"{manager.id}_judge", # Append _judge to the original ID
        lm_api_key=manager.lm_api_key,
        lm_api_base=manager.lm_api_base,
        model="deepseek/deepseek-chat-v3-0324", # Specify the fixed judge model here
        lm_usages=[], # Start with empty usage for this call
        mcp_rts=[],
        mcp_retry_times=[]
    )

    response_content, _, _ = call_lm(messages, judge_manager, logger, temperature=0.01)

    # Optionally, you might want to aggregate the judge_manager's usage back to the original manager
    # manager.lm_usages.extend(judge_manager.lm_usages)

    return "true" in response_content.lower()


def normalize_number_str(number_str: str) -> float:
    # we replace these common units and commas to allow
    # conversion to float
    for char in ["$", "%", ","]:
        number_str = number_str.replace(char, "")
    try:
        return float(number_str)
    except ValueError:
        print(f"String {number_str} cannot be normalized to number str.")
        return float("inf")


def split_string(
        s: str,
        char_list: list[str] = [",", ";"],
) -> list[str]:
    pattern = f"[{''.join(char_list)}]"
    return re.split(pattern, s)

def normalize_str(input_str, remove_punct=True) -> str:
    """
    Normalize a string by:
    - Removing all white spaces
    - Optionally removing punctuation (if remove_punct is True)
    - Converting to lowercase
    Parameters:
    - input_str: str, the string to normalize
    - remove_punct: bool, whether to remove punctuation (default: True)
    Returns:
    - str, the normalized string
    """
    # Remove all white spaces. Required e.g for seagull vs. sea gull
    no_spaces = re.sub(r"\s", "", input_str)

    # Remove punctuation, if specified.
    if remove_punct:
        translator = str.maketrans("", "", string.punctuation)
        return no_spaces.lower().translate(translator)
    else:
        return no_spaces.lower()


def extract_answer_from_response(response: Optional[str]) -> str:
    """
    Extracts the final answer from the model's response string.
    Looks for <answer>...</answer> tags or \boxed{...} environment.
    If not found, returns the original string.
    Handles None input.
    """
    if response is None:
        return "None"

    # Prioritize <answer> tags
    answer_match = re.search(r'<answer>(.+?)</answer>', response, re.DOTALL)
    if answer_match:
        return answer_match.group(1).strip()

    # Then look for \boxed{}
    boxed_match = re.search(r'\\boxed{(.+?)}', response, re.DOTALL)
    if boxed_match:
        return boxed_match.group(1).strip()

    # If no specific pattern found, return the original response
    return response.strip()

def question_scorer(
        question: str, # Add question parameter
        model_answer: str,
        ground_truth: str,
        manager: ProcessManager, # Add manager parameter
        logger: logging.Logger
) -> bool:
    # Use LM for evaluation
    logger.info("Using LM for final answer evaluation.")
    is_correct = evaluate_final_answer(question, ground_truth, model_answer, manager, logger) # Use model_answer as prediction
    return is_correct # Return the boolean result

def mcp_metric(example: dspy.Example, pred: dspy.Prediction):
    return pred.success

if __name__ == "__main__":
    print(question_scorer("123", "123"))
    