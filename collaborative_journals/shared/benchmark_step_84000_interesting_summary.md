# Benchmark Reasoning — Step 84000: Interesting Cases Summary

**Context:** Step 84000 is the start of the generalized data run (84000→88000). The model had just switched from physics/clean filtered data to broad base (fineweb-edu). Benchmarks were run at the beginning of this run, so the model is in a distribution-shift state—loss and grad norm had spiked. Reasoning is largely garbled and repetitive (same patterns as the training conversation: "they'll have been…", "because it would have been…", "if you can you can…").

**Structure:** Each answer has two reasoning fields:
- **pre_selection_reasoning** — Generated before the model picks an answer (longer, more stream-of-consciousness)
- **reasoning** — The reasoning used for the final selection (often shorter or differently structured)

At this step, both are mostly incoherent. The "interesting" cases below are ones where the *wrong answer* or *question* is noteworthy, not the reasoning quality.

---

## Overview

| Benchmark | Accuracy | Correct / Total |
|-----------|----------|-----------------|
| Boolq | 50.6% | 253 / 500 |
| Piqa | 50.0% | 250 / 500 |
| Arc-Challenge | 25.4% | 127 / 500 |
| Arc-Easy | 24.0% | 120 / 500 |
| Hellaswag | 25.2% | 126 / 500 |
| Openbook-Qa | 22.2% | 111 / 500 |
| Agi-Eval-Lsat-Ar | 22.6% | 52 / 230 |
| Commonsense-Qa | 17.0% | 85 / 500 |

---

## Wrong Answers That Are Actually More Interesting

These are wrong answers where the model's choice is plausible, or the mistake reveals something about how it's thinking (or failing to think).

### 1. Power failure: Raincoats vs. Flashlights
**Q:** Which items would be most useful at home during a power failure?  
**Model chose:** raincoats and umbrellas  
**Correct:** flashlights and extra batteries  

*Interesting:* The model picked weather-related items instead of light/power. Plausible if it's pattern-matching "useful at home" to "outdoor/home emergencies" without grasping "power failure."

### 2. Vitamin D prisoner: Water vs. Milk
**Q:** A prisoner is kept in a stone room, unable to see the sun. The prisoner knows that he needs vitamin D to survive, so he…  
**Model chose:** asks for water  
**Correct:** asks for milk  

*Interesting:* Both are "asking for sustenance." Water is more basic; milk has vitamin D. The model latched onto the survival-request frame but not the vitamin-D constraint.

### 3. Moon echo: Temperature vs. No air
**Q:** In a deep valley on Earth, a person shouting will hear an echo. In a similar valley on the Moon, no echo will be heard. This is because…  
**Model chose:** the temperature on the Moon is too low  
**Correct:** there is no air on the Moon for the sound to travel through  

*Interesting:* Physics-style confusion. Temperature is a real Moon vs. Earth difference, but irrelevant for sound. The model seems to reach for "Moon is different" without the right causal link.

### 4. Desert animals: Absorb sunlight vs. Lose less water
**Q:** Many desert animals are only active at night. How does being active only at night most help them survive in a hot desert climate?  
**Model chose:** Their bodies absorb sunlight in the daytime while they sleep.  
**Correct:** Their bodies lose less water in the cool night air.  

*Interesting:* The model's answer is backwards—daytime activity would mean *more* sun exposure. It may be mixing "absorb sunlight" with "rest during day" or inverting cause and effect.

### 5. Meditation: Open eyes vs. Closed eyes
**Q:** How to Meditate — As a beginner, is it best to meditate with open or closed eyes?  
**Model chose:** open eyes in order to see what is going on around you  
**Correct:** closed eyes in order to avoid visual distractions  

*Interesting:* Both answers are defensible. The model chose "see what's going on" (situational awareness) over "avoid distractions" (focus). A subtle preference, not a clear error.

### 6. Sign in vs. Sign up
**Q:** How do you sign into your Chime account?  
**Model chose:** go to the sign up page, and enter your information then click sign up  
**Correct:** go to the login page, and enter your information then click sign in  

*Interesting:* Conceptual confusion between sign-in and sign-up. Same flow (page → enter info → click) but wrong action. Common confusion for models.

### 7. Octopus defense: Creating homes vs. Mimicking
**Q:** An octopus, when in danger and unable to swim to safety, may find itself…  
**Model chose:** creating new homes  
**Correct:** mimicking other things  

*Interesting:* "Creating homes" = hiding/shelter. "Mimicking" = camouflage. Both are defensive strategies. The model chose shelter over disguise.

### 8. Flower's life work: Grow tall vs. Be fertilized
**Q:** The life work of a flower is to…  
**Model chose:** grow very tall  
**Correct:** be successfully fertilized  

*Interesting:* Growth is visible and salient; fertilization is the reproductive goal. The model preferred the growth framing over the reproductive one.

### 9. Mixing substances: Sand and rocks vs. Water and soda
**Q:** A teacher wants to show how to combine two substances together. The two things that he can use in order to mix them completely are…  
**Model chose:** sand and rocks  
**Correct:** water and soda  

*Interesting:* Sand and rocks don't mix into a homogeneous solution; water and soda do. The model may be matching "combine" to solid materials rather than to dissolution/mixing.

### 10. Working from parents' point of view vs. Bending once
**Q:** (Hellaswag) Family Life: How to spend time with difficult parents as an adult. Setting boundaries—if you bend once…  
**Model chose:** Working from your parents' point of view shows that they need to respect these limits…  
**Correct:** Bending even once shows them that you are not strong in your convictions and will allow your parents to walk all over you.  

*Interesting:* The model chose empathy ("understand their point of view") over the boundary-enforcement message. A values/preference difference, not a factual error.

---

## Correct Answers Worth Noting

A few correct answers where the model got it right despite garbled reasoning:

- **Apple matter experiment:** "determining the mass of the whole apple, then determining the mass of the apple pieces" — Correct physics. The model chose the right answer even with incoherent reasoning.
- **Acid disposal:** "neutralize the solution with a base" — Correct lab procedure.
- **Iron and carbon for cutting implement:** Correct—steel.
- **Digging a hole:** "Place a shovel in the dirt and scoop the dirt into a pile nearby until you have a hole" — Correct and practical.

---

## Reasoning Pattern Observations

Across pre_selection_reasoning and reasoning:

- **Repetitive loops:** "if you can you can you can," "they would have been," "because it would have been used to be"
- **Near-coherent fragments:** "best answer," "most likely," "because it includes," "spread"
- **Physics contamination:** "carbon," "cylinder," "methods," "specification" — fragments from physics training
- **Meta-language:** "they'll have been helpful," "you would have been confused" — the model talking about confusion/help in the reasoning itself

The coherence scores (0.6–0.8) often reflect structural cues (bullets, connectors) rather than actual coherence. The content is largely the same repetitive patterns seen in the training conversation at step 84000.
