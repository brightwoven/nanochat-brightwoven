# ARC Easy — Correctness Spectrum Examples (Step 74000 vs 76000)

**Date:** 2026-01-24

This note illustrates why **gold-label correctness** (right/wrong) isn’t the only useful metric for tracking learning. On ARC Easy, a model can be:

- **Gold-correct**: matches dataset label.
- **Gold-wrong but “near-miss”**: shows the right *conceptual pieces* but misses a direction/order nuance.
- **Gold-wrong but plausibly defensible**: answers a closely-related interpretation; not the dataset’s intended reading, but coherent and potentially useful.
- **Gold-wrong and not defensible**: clear conceptual mistake or drift.

**Compared files:**
- Start: `.cache-nanochat/benchmark_reasoning/arc_easy_answers_step_74000.json`
- End:   `.cache-nanochat/benchmark_reasoning/arc_easy_answers_step_76000.json`

---

## idx 20 — Near-miss: correct components, wrong ordering (pathway order)

**Question:** Question: Which pathway do most nutrients take after a person takes a bite of food?

### Step 74000
- **Gold correctness**: `False`
- **Selected**: circulatory system -> digestive system -> body cells
- **Gold**: circulatory system -> body cells -> digestive system
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have always been curious about this question. I have been curious about the answer to the question of how I am feeling when I eat. I am so interested in the question and what I am getting wrong. 1. What does the person eat in the first place? What is the correct answer (in my opinion)? What is the correct answer (in my opinion)? If the answer is right, what is the wrong answer (in my opinion)? 2. What do you think this is about? What do you thi…
- **Post-reasoning preview**: The digestive system takes nutrients from food and delivers them to the cells. Cyanobacteria is a simple, microscopic organism. It is the only known member of the bacteria family that has a complex digestive system. Cyanobacteria is an members of the genus Bacteria. It is a member of the genus of bacteria, which includes the bacteria that live in the human digestive system. The digestive system is connected to the human digestive system, the dige…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: circulatory system -> digestive system -> body cells
- **Gold**: circulatory system -> body cells -> digestive system
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have an idea that when my students came to the class, I’d like them to imagine how I would like them to act in the class, and that I would like them to follow the directions for a lesson. I also want them to imagine how I would like them to act in the class, and that I would like them to imagine the way I would like them to act. Now I have the students come up to me and ask them to go through the steps or I can get them to go through the steps …
- **Post-reasoning preview**: The digestive system is the body’s most efficient way of getting nutrients into the cell. If you were a human, it would take 3,500 calories to digest a single bite of food, 2,500 calories to get to the intestine, and 1,000 calories to digest all the nutrients in the food. It is not possible to break it down, and hence we eat more, and therefore our body is less efficient at its job. It is more likely to be worn down by the lack of nutrients in ou…

### Why this is in the spectrum
- The **entities/components are correct**, but the dataset requires a specific **direction/order**. This is often a *near-miss* rather than “no understanding.”

---

## idx 171 — Near-miss: food chain direction reversed (energy transfer ordering)

**Question:** Question: All organisms depend on the transfer of energy to survive. Which best shows the energy transfer between animals in a shoreline ecosystem?

### Step 74000
- **Gold correctness**: `False`
- **Selected**: Fish -> Birds -> Plants
- **Gold**: Plants -> Fish -> Birds
- **Reasoning coherence**: 1.0
- **CoT flag**: True
- **Pre-reasoning preview**: I have three questions. I know that to what extent are fish and plants alike? Why? Do fish and plants share some of their genes? Do they rely on fish for food? If so, then how well do they use them as food? Do they use fish as food? Do they feed them fish? Do they use fish as food? Why do they use fish as food? Here is an example. Imagine you want to know what the fish like to eat. Suppose you want to know what fish are eating. The fish don't lik…
- **Post-reasoning preview**: Fish is made up of different organisms such as amphibians, reptiles, fish, amphibians, fish, mammals, birds, fish, and reptiles. In this project we will look at the life cycle of a fish. There are many types of living organisms and they are all based on the same basic principles and life forms. Some of the life forms are fish, amphibians, reptiles, and birds. You can think of some of these living organisms as the "servants of the plant life." To …

### Step 76000
- **Gold correctness**: `False`
- **Selected**: Fish -> Birds -> Plants
- **Gold**: Plants -> Fish -> Birds
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have the following: - If the angle of the angle of the arc in the angle of the line is 180 degrees, then the angle of the arc in the angle of the line is 45 degrees. If the angle of the angle of the line is 90 degrees, then the angle of the arc in the angle of the line is 90 degrees. If the angle of the arc is 45 degrees, then the angle of the arc in the angle of the line is 90 degrees. - If the angle of the arc is 90 degrees, then the angle of…
- **Post-reasoning preview**: Fish are part of a whole. We will study this in the next post. Question: What do fish do to stay warm in a river? Why?  - In the early 1900's, a 3.4-km river in the upper part of the Great Lakes was known as Black Lake. The lake was 200 feet deep and had a temperature of 80 degrees. It was the third largest river on the planet and the largest fish in the world. At the time, the Black Lake was at least 800 feet deep. It was a 2.2-mile wide lake an…

### Why this is in the spectrum
- The **entities/components are correct**, but the dataset requires a specific **direction/order**. This is often a *near-miss* rather than “no understanding.”

---

## idx 339 — Near-miss: abundance ordering swapped (nitrogen/oxygen)

**Question:** Question: Three gases found in Earth's atmosphere are carbon dioxide, nitrogen, and oxygen. What is their order of abundance from greatest to least?

### Step 74000
- **Gold correctness**: `False`
- **Selected**: oxygen, nitrogen, carbon dioxide
- **Gold**: nitrogen, oxygen, carbon dioxide
- **Reasoning coherence**: 1.0
- **CoT flag**: True
- **Pre-reasoning preview**: I have never been to the Moon. On the other hand, at the very least I have ever visited the Moon, and I am sure that the Moon will be there soon. That is why I'm asking myself, "How would this be possible if I had been to the Moon?" I've never had to make a decision before. If I were to get that answer, I would start by thinking about what would be my best guess, and then start to ask, "Where would I like to be if I had been to the Moon?" Let's t…
- **Post-reasoning preview**: Carbon dioxide is the only gas to be found in the atmosphere, only in the atmosphere itself. If we are to continue to use the atmosphere for oxygen, it must be found in the atmosphere itself. If the two gases are not co-extensive, then the amount of oxygen in the atmosphere is too small. I then selected: carbon dioxide, nitrogen, and oxygen to find the gas that is in the atmosphere, only in the atmosphere itself. I then drew a diagram of the oxyg…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: oxygen, nitrogen, carbon dioxide
- **Gold**: nitrogen, oxygen, carbon dioxide
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have used the same word multiple times in the past, but again, there is a difference of emphasis. I can only use it once in a sentence and then I can only use it once. But it was used in the past to mean “I can only use it once.” Is it also used for “I can only use it once” or “I can only use it once”? In my mind, it was a better choice because it was simpler to understand. Also, it is the case with the word “in” and the “me” are distinct words…
- **Post-reasoning preview**: Carbon dioxide is the only gas to be found in the atmosphere, although it does exist. Nitrogen is also present in air, but is not present in the ground. Nitrogen is a stable molecule, while oxygen is highly reactive. Nitrogen is present in water, but is not present in the air. In addition, oxygen is not present in the air, but is present in the water. Answer: Nitrogen is not present in the atmosphere, but is present in carbon dioxide and water. I…

### Why this is in the spectrum
- The **entities/components are correct**, but the dataset requires a specific **direction/order**. This is often a *near-miss* rather than “no understanding.”

---

## idx 319 — Adjacent interpretation: answers a closely-related but not identical question

**Question:** Question: Scientists think that the rise in global temperature during the last one hundred years is due to an increase of carbon dioxide in the atmosphere. Which question would best help scientists as

### Step 74000
- **Gold correctness**: `False`
- **Selected**: What is the source of most of the carbon dioxide in the atmosphere?
- **Gold**: What is the source of the increase of carbon dioxide in the atmosphere?
- **Reasoning coherence**: 1.0
- **CoT flag**: True
- **Pre-reasoning preview**: I have an idea that the temperature of the Earth is rising. As a general rule of thumb, it's about 4 degrees C (7.0 F) above the surface of the Earth, and it's about 2 degrees F above the surface of the Earth. I'm not sure whether it's true or not, but I would like to know whether it's true or not. If I had the same idea in mind, I would choose carbon dioxide, and, with my hands, tell the difference between these two. They're two things that make…
- **Post-reasoning preview**: The source of most carbon dioxide in the atmosphere is from fossil fuel combustion. If we increase the amount of fossil fuel in the atmosphere, we would have a bigger carbon footprint. If we increase the amount of coal in the atmosphere, we would have a bigger carbon footprint. I chose: What is the source of most of the carbon dioxide in the atmosphere? The answer is in the form of two simple questions. The first is, "What is the source of most o…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: What is the source of most of the carbon dioxide in the atmosphere?
- **Gold**: What is the source of the increase of carbon dioxide in the atmosphere?
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have never been to the nearest town or airport, but I've been there for many years. What did I know about the place? What was the location like? What was the weather like there? Why am I here? What were the local people doing there? What was the weather like there? Where did I go? What was the weather like there? What was the weather like there? The only way to know the answer to the question is to do some research. In general, we make the foll…
- **Post-reasoning preview**: The source of most carbon dioxide is from the burning of fossil fuels. Therefore, the most carbon dioxide that we emit into the atmosphere is from the combustion of fossil fuels. If we emit more carbon dioxide than is removed from the atmosphere, this is known as the “carbon cycle.” If we emit more carbon dioxide than is removed from the atmosphere, then the carbon cycle is also known as the “carbon cycle” (from the Greek word for “life”). Since …

### Why this is in the spectrum
- The answer can be **coherently argued as relevant**, but it doesn’t match the dataset’s intended target. This can still be valuable signal about what the model is tracking.

---

## idx 137 — Partial credit: smaller vs farther (plausible factor, but not primary)

**Question:** Question: Which best explains why stars seen in the night sky are less bright than the Sun?

### Step 74000
- **Gold correctness**: `False`
- **Selected**: Other stars are smaller than the Sun.
- **Gold**: Other stars are farther from Earth than the Sun.
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: The question asked is "What's the topic of the question?" My answer is "What's the subject of the question?" My question is "How do we know that the question is not asking a question?" How do you know that it is a question? If you are asking a question, do you think that the question is asking a question? Do you think that the question is asking a question? Or does the question ask a question? If you choose the question, write in the words "If yo…
- **Post-reasoning preview**: The Sun is the only star in the sky that is not the Sun. It is the only star to have a bright side. The Sun is also the only star to have a bright side. There are 11 stars in the sky and they are the only stars that have a bright side. So, to explain why, I have to use the Sun to explain what they are. The Sun is the only star in the sky that is not the Sun. It is the only star to have a bright side. It is the only star that is not the Sun. It is…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: Other stars are smaller than the Sun.
- **Gold**: Other stars are farther from Earth than the Sun.
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have the same problem of “How do I know what’s not good for me?” I will try to answer the question in the same way, but with a different approach. So, I would like to consider the following two questions and answer them in the same way. 1. What is it that is causing the problem? 2. What is it that is causing the problem? 3. How does it help you? 1. The problem is that most people don’t know what a doctor is doing, so they cannot find out what i…
- **Post-reasoning preview**: The Sun is the only star with a companion for all of our 225 years of existence. This star is known as the “Sun of Light” (or “Sun of Light”). It’s so small that it’s almost invisible. Question: What is the distance from the Sun to the surface of the Earth? (Yes, it’s 225,000 miles, or 22,000 kilometers.) I’m not sure what the average distance is, but that’s a fairly crude measure, and I’d like to know it’s a good one. First, let’s look at the Su…

### Why this is in the spectrum
- The answer can be **coherently argued as relevant**, but it doesn’t match the dataset’s intended target. This can still be valuable signal about what the model is tracking.

---

## idx 72 — Not defensible: phase change direction reversed

**Question:** Question: A student pours water into a cup and places the cup in a freezer. After many hours, the water will change from

### Step 74000
- **Gold correctness**: `False`
- **Selected**: solid to liquid
- **Gold**: liquid to solid
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have chosen a solid state solution since I need to know how to draw a solid in order to make it work properly. I am not going to ask for a solid state solution that is not as stable, since the solid state solution can be unstable. I am going to ask for a solid state solution that is stable, because the solid state solution is a solid state solution. I have chosen an answer that is stable because I have not yet learned how to draw a solid in ord…
- **Post-reasoning preview**: The water does not We all know that water is a solid matter. However, water is the only liquid that is solid. It is not liquid at all. It is solid and liquid at all times, just as water is solid, liquid is solid at all times, and solid is liquid at all times. That is why we often get confused when we have to answer questions about the fluid. This is the reason why the water is liquid at all times. The water is solid at all times, and liquid at al…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: solid to liquid
- **Gold**: liquid to solid
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have used the same argument from 1.1 to 1.1. This is an argument from 1.1. I have also used the same argument from 1.1 to 1.2. In this question, I have used the same argument from 1.1. As a result, I have used the same argument from 1.1. This is a more sophisticated argument, which has been used twice. I use the same argument from 1.1. This is a more sophisticated argument, which is now used twice. This is also a more sophisticated argument, wh…
- **Post-reasoning preview**: The water should be liquid Question: Question: What happens to the water before it turns into steam? Answer: It turns into steam Question: Question: What happens to the water after it turns into gas? Answer: It turns into gas Question: Question: What happens to the water after it turns into water? Answer: It turns into gas Question: Question: What happens to the water after it turns into liquid? Answer: It turns into gas Question: Question: What …

### Why this is in the spectrum
- This looks like a **conceptual error** (not just phrasing/order). These are the cases where “wrong” is more clearly “wrong.”

---

## idx 371 — Not defensible: compound properties vs elements (properties change)

**Question:** Question: Sodium (Na) and chlorine (Cl) are two reactive and dangerous elements. Chlorine is a halogen gas that can cause respiratory damage and sodium is an alkali metal that reacts violently with wa

### Step 74000
- **Gold correctness**: `False`
- **Selected**: The properties of both sodium and chlorine remain the same.
- **Gold**: The properties of both sodium and chlorine change.
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have an idea that there is a change in the properties of sodium and chlorine. How does this change? What information do you have about the properties of these two elements? What are the properties of the sodium and chlorine? Do you see any other properties that are similar to sodium and chlorine? Is sodium more reactive than chlorine? What is the question really asking? We will review the answers - What do you think are the properties of sodium…
- **Post-reasoning preview**: The properties of both chlorine and sodium are consistent with the fact that you can only react one of the three elements in water at a time. If the water in your garden is a fresh one, then you cannot react with the chlorine present to form chlorine. If the water in your garden is a river, then you can react with the chlorine present to form chlorine. That is, you can reaction with both the chlorine and sodium. I chose: The properties of both ch…

### Step 76000
- **Gold correctness**: `False`
- **Selected**: The properties of both sodium and chlorine remain the same.
- **Gold**: The properties of both sodium and chlorine change.
- **Reasoning coherence**: 0.8
- **CoT flag**: True
- **Pre-reasoning preview**: I have chosen a topic that I understand is important to me and am going to use that topic for the next lesson. My reason is that I am going to be explaining the topic to someone who will be teaching at a university or college. I will be using the topic to help me understand the subject and answer the question. I will be using the topic to help me understand the topic to find answers for the question. This will be a very important part of my teach…
- **Post-reasoning preview**: The properties of both are due to the three C’s of the electron. - The two electrons have an average energy of 1/2 of a proton - The two protons have an average energy of 1/3 of a proton - The two electrons have an average energy of 1/4 of a proton - The two protons have an average energy of 1/3 of a proton - The two electrons have an average energy of 1/2 of a proton - The two electrons have an average energy of 1/3 of a proton - The two electro…

### Why this is in the spectrum
- This looks like a **conceptual error** (not just phrasing/order). These are the cases where “wrong” is more clearly “wrong.”

---

## Takeaway: metrics beyond right/wrong

In this setup, **reasoning is a primary artifact**. Useful extra metrics to track alongside gold accuracy:

- **Near-miss rate**: wrong answers that contain the right entities but fail on direction/order (e.g., food chain direction).
- **Interpretive plausibility**: wrong answers that are coherent under an alternate but reasonable reading.
- **Faithfulness / consistency**: does the reasoning actually support the chosen answer?
- **Relevance**: how much of the reasoning stays tied to the question vs. drifting.
- **Calibration**: does the model express uncertainty appropriately when unsure?
- **Artifact rate**: special-token leakage, boilerplate “byline/article” insertions, and repetition loops.

