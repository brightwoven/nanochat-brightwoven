#!/usr/bin/env python3
"""
Evaluate concept mastery using custom mastery questions.

This script tests whether a model has truly mastered a concept, not just
performed well on benchmarks. It's designed to determine if a concept is
ready for layer freezing.

After the test, a chat check-in lets you discuss the test with the model
and see if it has any questions. Skip it with --no-chat-check-in.

Usage:
    python scripts/evaluate_concept_mastery.py neuroscience --step 60000
    python scripts/evaluate_concept_mastery.py physics --step 60000
    python scripts/evaluate_concept_mastery.py physics --step 80000 --no-chat-check-in  # no chat
"""

import json
import sys
import os
import argparse
from pathlib import Path
from typing import Dict, List, Any
from contextlib import nullcontext
import torch
from nanochat.common import compute_init, compute_cleanup, print0, get_base_dir, autodetect_device_type
from nanochat.checkpoint_manager import load_model_from_dir
from nanochat.common import get_base_dir
from nanochat.engine import Engine

def load_mastery_questions(concept: str) -> Dict:
    """Load mastery questions for a concept."""
    script_dir = Path(__file__).parent
    questions_file = script_dir / "concept_mastery_questions" / f"{concept}_mastery.json"
    
    if not questions_file.exists():
        raise FileNotFoundError(
            f"Mastery questions not found for concept '{concept}'. "
            f"Expected: {questions_file}"
        )
    
    with open(questions_file, 'r') as f:
        return json.load(f)

def evaluate_answer(
    answer: str,
    question: Dict,
    model_response: str
) -> Dict[str, Any]:
    """
    Evaluate a model's answer to a mastery question.
    
    Returns a score dictionary with various metrics.
    """
    answer_lower = answer.lower()
    model_lower = model_response.lower()
    ev = question.get("evaluation", {})

    # Required concepts/keywords: must_include, or fall back to must_connect / must_integrate
    must_include = ev.get("must_include", [])
    must_connect = ev.get("must_connect", [])
    must_integrate = ev.get("must_integrate", [])
    # Use must_include if present; else use must_connect or must_integrate (same check: terms in answer)
    concept_terms = must_include if must_include else (must_connect or must_integrate)
    if not concept_terms and isinstance(concept_terms, list):
        concept_terms = []
    # Normalize to list of strings (some JSON might have mixed formats)
    if not isinstance(concept_terms, list):
        concept_terms = [concept_terms] if concept_terms else []
    concept_terms = [str(t).strip() for t in concept_terms if t]

    found_concepts = []
    missing_concepts = []
    for term in concept_terms:
        term_lower = term.lower()
        if term_lower in model_lower:
            found_concepts.append(term)
        else:
            # Accept if any significant word from the phrase appears (e.g. "newton" for "Newton's laws")
            words = [w.strip("'") for w in term_lower.split() if len(w.strip("'")) > 2]
            if any(w in model_lower for w in words):
                found_concepts.append(term)
            else:
                missing_concepts.append(term)

    # Calculate concept coverage (when no keyword list is defined, use element coverage so we don't show 0%)
    concept_coverage = len(found_concepts) / len(concept_terms) if concept_terms else None  # None = use elements

    # Check for expected elements (more flexible)
    expected_elements = ev.get("expected_elements", [])
    found_elements = sum(1 for elem in expected_elements if any(word in model_lower for word in elem.lower().split()[:3]))
    element_coverage = found_elements / len(expected_elements) if expected_elements else 0.0

    # If no concept keyword list was defined (e.g. must_show/must_reason only), use element coverage for concept display
    if concept_coverage is None:
        concept_coverage = element_coverage

    # Basic reasoning quality heuristics
    reasoning_quality = question.get("evaluation", {}).get("reasoning_quality", "medium")
    depth = question.get("evaluation", {}).get("depth", "medium")
    
    # Length check (longer answers often indicate more thorough reasoning)
    length_score = min(len(model_response) / 200.0, 1.0)  # Normalize to 200 chars
    
    # Calculate scores based on question type
    scoring = question.get("scoring", {})
    foundational_score = concept_coverage * scoring.get("foundational", 0.0)
    application_score = element_coverage * scoring.get("application", 0.0)
    integration_score = element_coverage * scoring.get("integration", 0.0)
    reasoning_score = (concept_coverage + element_coverage) / 2 * scoring.get("reasoning", 0.0)
    
    # Overall score for this question
    question_score = (
        foundational_score +
        application_score +
        integration_score +
        reasoning_score
    ) / sum(scoring.values()) if sum(scoring.values()) > 0 else 0.0
    
    return {
        "question_id": question.get("id"),
        "question_type": question.get("type"),
        "concept_coverage": concept_coverage,
        "element_coverage": element_coverage,
        "found_concepts": found_concepts,
        "missing_concepts": missing_concepts,
        "found_elements": found_elements,
        "total_elements": len(expected_elements),
        "length_score": length_score,
        "foundational_score": foundational_score,
        "application_score": application_score,
        "integration_score": integration_score,
        "reasoning_score": reasoning_score,
        "question_score": question_score,
        "reasoning_quality": reasoning_quality,
        "depth": depth
    }

def generate_answer(
    model,
    tokenizer,
    engine: Engine,
    question: str,
    device: torch.device,
    autocast_ctx,
    max_tokens: int = 512
) -> str:
    """Generate an answer to a mastery question."""
    prompt = f"Question: {question}\n\nPlease think through your answer and explain your reasoning clearly.\n\nAnswer:"
    
    # Ensure model is in eval mode and on correct device
    model.eval()
    
    with torch.no_grad(), autocast_ctx:
        tokens = tokenizer.encode(prompt)
        bos = tokenizer.get_bos_token_id()
        if bos is not None:
            tokens.insert(0, bos)
        
        # Convert tokens to tensor with correct dtype
        tokens_tensor = torch.tensor([tokens], dtype=torch.long, device=device)
        
        # Generate response
        sample, _ = engine.generate_batch(
            tokens,
            num_samples=1,
            max_tokens=max_tokens,
            temperature=0.7,
            top_k=50
        )
    
    answer = tokenizer.decode(sample[0])
    return answer

def evaluate_concept_mastery(
    concept: str,
    model,
    tokenizer,
    engine: Engine,
    device: torch.device,
    autocast_ctx,
    step: int = None
) -> Dict[str, Any]:
    """Evaluate mastery of a concept using mastery questions."""
    # Load questions
    mastery_data = load_mastery_questions(concept)
    questions = mastery_data["questions"]
    thresholds = mastery_data["mastery_thresholds"]
    
    print0(f"\n{'='*70}")
    print0(f"Evaluating Concept Mastery: {concept.upper()}")
    print0(f"{'='*70}\n")
    
    results = []
    category_scores = {
        "foundational": [],
        "application": [],
        "integration": [],
        "reasoning": []
    }
    
    # Evaluate each question
    for i, question in enumerate(questions, 1):
        print0(f"[{i}/{len(questions)}] {question['type'].upper()}: {question['question'][:80]}...")
        
        # Generate answer
        answer = generate_answer(model, tokenizer, engine, question["question"], device, autocast_ctx)
        
        # Evaluate answer
        evaluation = evaluate_answer(answer, question, answer)
        evaluation["question"] = question["question"]
        evaluation["answer"] = answer
        results.append(evaluation)
        
        # Track by category
        category_scores[question["type"]].append(evaluation["question_score"])
        
        print0(f"  Score: {evaluation['question_score']:.2%} | "
              f"Concepts: {evaluation['concept_coverage']:.2%} | "
              f"Elements: {evaluation['element_coverage']:.2%}")
        print0()
    
    # Calculate overall scores
    overall_scores = {
        "foundational": sum(category_scores["foundational"]) / len(category_scores["foundational"]) if category_scores["foundational"] else 0.0,
        "application": sum(category_scores["application"]) / len(category_scores["application"]) if category_scores["application"] else 0.0,
        "integration": sum(category_scores["integration"]) / len(category_scores["integration"]) if category_scores["integration"] else 0.0,
        "reasoning": sum(category_scores["reasoning"]) / len(category_scores["reasoning"]) if category_scores["reasoning"] else 0.0
    }
    
    # Overall mastery score (weighted average)
    overall_mastery = (
        overall_scores["foundational"] * 0.25 +
        overall_scores["application"] * 0.25 +
        overall_scores["integration"] * 0.20 +
        overall_scores["reasoning"] * 0.30
    )
    
    # Check against thresholds
    mastery_achieved = (
        overall_mastery >= thresholds["overall_score"] and
        overall_scores["foundational"] >= thresholds["foundational_min"] and
        overall_scores["application"] >= thresholds["application_min"] and
        overall_scores["integration"] >= thresholds["integration_min"] and
        overall_scores["reasoning"] >= thresholds["reasoning_min"]
    )
    
    # Print summary
    print0(f"\n{'='*70}")
    print0("MASTERY EVALUATION SUMMARY")
    print0(f"{'='*70}\n")
    print0(f"Overall Mastery Score: {overall_mastery:.2%}")
    print0(f"  Foundational: {overall_scores['foundational']:.2%} (min: {thresholds['foundational_min']:.2%})")
    print0(f"  Application: {overall_scores['application']:.2%} (min: {thresholds['application_min']:.2%})")
    print0(f"  Integration: {overall_scores['integration']:.2%} (min: {thresholds['integration_min']:.2%})")
    print0(f"  Reasoning: {overall_scores['reasoning']:.2%} (min: {thresholds['reasoning_min']:.2%})")
    print0()
    
    if mastery_achieved:
        print0("✅ CONCEPT MASTERY ACHIEVED - Ready for layer freezing!")
    else:
        print0("⚠️  Concept mastery not yet achieved. Continue training.")
        print0(f"   Need: {thresholds['overall_score']:.2%}, Got: {overall_mastery:.2%}")
    print0()
    
    return {
        "concept": concept,
        "step": step,
        "overall_mastery": overall_mastery,
        "category_scores": overall_scores,
        "mastery_achieved": mastery_achieved,
        "thresholds": thresholds,
        "question_results": results
    }


def _generate_chat_response(
    model,
    tokenizer,
    engine: Engine,
    prompt: str,
    device: torch.device,
    autocast_ctx,
    max_tokens: int = 384,
) -> str:
    """Generate one chat turn from a prompt (e.g. context + conversation so far + 'Assistant:')."""
    model.eval()
    with torch.no_grad(), autocast_ctx:
        tokens = tokenizer.encode(prompt)
        bos = tokenizer.get_bos_token_id()
        if bos is not None:
            tokens.insert(0, bos)
        tokens_tensor = torch.tensor([tokens], dtype=torch.long, device=device)
        sample, _ = engine.generate_batch(
            tokens,
            num_samples=1,
            max_tokens=max_tokens,
            temperature=0.7,
            top_k=50,
        )
    return tokenizer.decode(sample[0]).strip()


def run_chat_checkin(
    concept: str,
    results: Dict[str, Any],
    model,
    tokenizer,
    engine: Engine,
    device: torch.device,
    autocast_ctx,
) -> None:
    """
    After the mastery test, offer an interactive chat so you can discuss the test
    with the model and see if it has any questions.
    """
    mastery = results["overall_mastery"]
    achieved = results["mastery_achieved"]
    step = results.get("step")
    step_str = f" (step {step})" if step is not None else ""

    intro = (
        f"We just finished the {concept} mastery evaluation{step_str}. "
        f"Overall score: {mastery:.1%}. "
        + ("Mastery was achieved." if achieved else "Mastery was not yet achieved.")
        + " You can ask questions about the test or the material, and I can ask you if you have any questions."
    )
    prompt_prefix = f"{intro}\n\n"
    conversation: List[str] = []  # alternating "Human: ...", "Assistant: ..." lines

    print0("")
    print0("=" * 70)
    print0("CHAT CHECK-IN")
    print0("=" * 70)
    print0("Chat with the model about the test. Type your message and press Enter.")
    print0("The model can ask you questions; you can ask it about the test or the material.")
    print0("Type 'done', 'quit', or an empty line to finish.")
    print0("")

    # Model speaks first: respond to the intro so we see a reply even when not interactive
    conversation.append("Assistant:")
    full_prompt = prompt_prefix + "\n\n".join(conversation)
    reply = _generate_chat_response(
        model, tokenizer, engine, full_prompt, device, autocast_ctx
    )
    if "Assistant:" in reply:
        reply = reply.split("Assistant:")[-1].strip()
    if "\n\nHuman:" in reply:
        reply = reply.split("\n\nHuman:")[0].strip()
    conversation[-1] = f"Assistant: {reply}"
    print0(f"Model: {reply}")
    print0("")

    while True:
        try:
            user_line = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print0("\n(Exiting chat.)")
            break
        if not user_line or user_line.lower() in ("done", "quit", "exit", "q"):
            print0("Chat check-in finished.")
            break

        conversation.append(f"Human: {user_line}")
        conversation.append("Assistant:")
        full_prompt = prompt_prefix + "\n\n".join(conversation)
        reply = _generate_chat_response(
            model, tokenizer, engine, full_prompt, device, autocast_ctx
        )
        # Trim so we only keep the new reply (in case decode included extra tokens)
        if "Assistant:" in reply:
            reply = reply.split("Assistant:")[-1].strip()
        if "\n\nHuman:" in reply:
            reply = reply.split("\n\nHuman:")[0].strip()

        conversation[-1] = f"Assistant: {reply}"
        print0(f"Model: {reply}")
        print0("")


def main():
    parser = argparse.ArgumentParser(description="Evaluate concept mastery")
    parser.add_argument("concept", help="Concept to evaluate (e.g., neuroscience, physics)")
    parser.add_argument("--step", type=int, help="Training step to evaluate")
    parser.add_argument("--model-tag", default="d12", help="Model tag")
    parser.add_argument("--output", help="Output JSON file for results")
    parser.add_argument(
        "--no-chat-check-in",
        action="store_true",
        help="Skip the post-test chat check-in (useful for non-interactive runs)",
    )
    parser.add_argument(
        "--force-chat-check-in",
        action="store_true",
        help="Run the chat check-in even when stdin is not a terminal (model speaks first, then exits on EOF). To actually type and chat, run this script in your own terminal without this flag.",
    )
    args = parser.parse_args()
    
    # Initialize
    device_type = autodetect_device_type()
    compute_init(device_type)
    device = torch.device(device_type)
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
    
    # Load model
    print0(f"Loading model (tag: {args.model_tag}, step: {args.step})...")
    base_dir = get_base_dir()
    checkpoints_dir = os.path.join(base_dir, "base_checkpoints")
    model, tokenizer, _ = load_model_from_dir(
        checkpoints_dir,
        device=device,
        phase="eval",
        model_tag=args.model_tag,
        step=args.step
    )
    
    # Create engine
    engine = Engine(model, tokenizer)
    
    # Evaluate mastery
    results = evaluate_concept_mastery(
        args.concept,
        model,
        tokenizer,
        engine,
        device,
        autocast_ctx,
        step=args.step
    )
    
    # Save results
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print0(f"✅ Results saved to: {args.output}")

    # Post-test chat check-in: chat with the model about the test and see if it has questions
    if not args.no_chat_check_in:
        if sys.stdin.isatty() or args.force_chat_check_in:
            run_chat_checkin(
                args.concept,
                results,
                model,
                tokenizer,
                engine,
                device,
                autocast_ctx,
            )
        else:
            print0("")
            print0("(Chat check-in skipped — not a terminal. Run in a shell to chat with the model after the test, or use --force-chat-check-in.)")

    compute_cleanup()

if __name__ == "__main__":
    main()

