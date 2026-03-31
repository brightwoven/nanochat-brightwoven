# Benchmark pre/post reasoning and chain-of-thought check-in

**Step:** 100000 (post 100k)

Check-in using existing step-100k benchmark reasoning outputs. (When a new long benchmark run completes, re-run for that step: `python3 scripts/benchmark_pre_post_cot_checkin.py --step <step> --samples 4`.)

Aggregate stats and **randomly sampled examples** from benchmark reasoning runs. Pre-selection = reasoning before answer; post-selection = reasoning after answer; Coherence = internal consistency of reasoning with selected answer; CoT = chain-of-thought detection.

**Reasoning prompt update (this run):** The benchmark reasoning prompts in `core_eval.py` were updated (post–98k run) to encourage *"explaining not just asking"* and *"use statements around your process"*—without suppressing questions. This check-in is the first chance to see if that change helped: compare **coherence** (avg per benchmark) and the **pre/post excerpt quality** in the random examples below. A later run (e.g. after the long benchmark pass) can be compared to this baseline. See `POST_RUN_TODO_after_98k_run.md` and `REASONING_COHERENCE_EVALUATION_AND_BOOST.md` for context.

---

## Overall metrics

| Benchmark | Accuracy | Pre len (avg) | Post len (avg) | Coherence (avg) | CoT % |
|-----------|----------|---------------|----------------|-----------------|-------|
| agi_eval_lsat_ar | 22.61% | 3968 | 3498 | 0.38 | 90.9% |
| arc_challenge | 25.80% | 4035 | 3993 | 0.56 | 99.2% |
| arc_easy | 28.00% | 4039 | 4077 | 0.53 | 100.0% |
| boolq | 45.60% | 3991 | 3680 | 0.38 | 96.6% |
| commonsense_qa | 17.00% | 3977 | 3783 | 0.39 | 100.0% |
| hellaswag | 25.00% | 4085 | 3901 | 0.76 | 99.6% |
| openbook_qa | 22.80% | 4007 | 4064 | 0.52 | 100.0% |
| piqa | 52.80% | 3996 | 4004 | 0.66 | 99.6% |

---

## Random examples (pre → post, coherence, CoT)

### agi_eval_lsat_ar

#### Example 1 ✗

**Q:** Passage: A detective is trying to determine the order in which a criminal recruited seven accomplices—Peters, Quinn, Rovero, Stanton, Tao, Villas, and White. In addition to discovering that the suspec

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is what is a "the correct answer is the question is correct answer.
What was "what do you have you think about what is it? The information to a question, how can you want to do you have to the person?
What do you are you? What is the answer is? Is your answer that you're going to you know. What is this?
Which of your questions?
If you think you think…

**Post-selection reasoning (excerpt):**
> "I asked to be given up of the only one of the one of the first person, who is a group was to the other
A new to try to determine the group of the first. If he came to the two choices for the group of the right of the group of the group in the most important things that the group of the group of the group who were talking about the white group, a small…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Passage: A corporate manager is selecting employees for a research team. The team will include at least four employees, all from among the following eight: Myers, Ortega, Paine, Schmidt, Thomson, Wong

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is
If the
1. Use the answer is a lot of this is not one to do you are we know what you will be the correct answers. Is it is, a question and if we must be a good?
I have the answer is the best way to be more than what is in the right answer is the answer for a good or an item and ask why? Didn?
You will be done? What is you are you?
a) What has…

**Post-selection reasoning (excerpt):**
> The problem and the most interesting that all its structure of the first case, it is the left. If the other people have a group of the group of the problem is a problem for the problem in the group in the group. How are the problem is the "real" is the answer is an individual and the first, the "What is not the most important one to be found, this problem,…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Passage: At a concert, exactly eight compositions—F, H, L, O, P, R, S, and T—are to be performed exactly once each, consecutively and one composition at a time. The order of their performance must sat

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is in the question? (The right side of the question or whether we are they are a
1. In fact, you think of a given.
I was the question? (or: the questions to be a
In fact, and the question is a question is the question is
What do you want to identify the question and how you think?
4. What is a decision is true. How can be answered
What is the answer
to…

**Post-selection reasoning (excerpt):**
> The second (for the
a.
Note: The reason, T' are the third.
b, B is an important to be a time of the left side of the first three
the one
of A and the two ways: The two are the A and the second, which is an important feature of the two examples of the
The third of the "C, the same group. It is not the first is the same, the most part of the third…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Passage: A concert promoter is filling the six slots at a benefit concert. The slots, from earliest to latest, are numbered slot one through slot six. The slots will be filled by six bands—Uneasy, Veg

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is one of a function
If you write a bit of the left out the other words? If the answer in the answer to the question. Why? What is the answer is one is, is that, the answer, so much as you have a question. What is the answer is an example: What is the answer is the answer is the answer is you need to give the test, I think you ask, but a question, and…

**Post-selection reasoning (excerpt):**
> The first is a 7/11:
There are
This is a few hundred thousand hits and a series of a high, 1/4 x 0. The two are at the number of a very large number of the other.5. The last two, 1. The last three
ex, 1. If one, the number of the most common question. For each 3 and 3 is 1/2. It is the two possible solution for a new design is a 124. There is the same…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

---

### arc_challenge

#### Example 1 ✗

**Q:** Question: Which renewable resource is generated by air convection currents?

**Selected:** fossil fuel energy

**Pre-selection reasoning (excerpt):**
> What is energy, what's going to take advantage of the question in the problem is to change, how much?
The question is a question, what's in the answer is the question and what do you have questions about the answers:
a) what is the answer to answer is the answer is an answer.
What is the answer is the answer to the answer? A: What is it?"
"Is this answer.…

**Post-selection reasoning (excerpt):**
> What is, and the questions and it: you need to understand a decision
The following questions to answer this question and why you have to come to solve this question of the answer? In this, it? I have a lot of thinking about how to answer is the answer is a particular question
The next question about the question. This is that the questions? Which one of the…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Question: Which physical features are part of an animal that would most likely be classified as a reptile?

**Selected:** scales, moist skin, and fins

**Pre-selection reasoning (excerpt):**
> What is, and what is your question; "The answer to question and answers to ask questions that the question. Can you are you will you have any of the answer is a question and how can you think is a question is important that you think about the answer is the answer. I think, why can you do you may be done and why are you answer with?
10. How is that? Do you…

**Post-selection reasoning (excerpt):**
> What is
How can get you get up? The brain, in the
What happens to answer the answers to understand that you have a real
How does it is the
a?
What's just the same way to understand these problems with your brain is the correct answer is the best way.
You do you need to ask questions are not your answer to solve them?
7. How is a good questions and why is…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: In order to compare the results of an experiment among different groups, each group must

**Selected:** start the experiment at the same time.

**Pre-selection reasoning (excerpt):**
> What is, you are two ways to measure: What is a specific goal, and why? Are there is the questions that you have to be a new one answer that you have to identify the correct answer is wrong answer. You've found in your answer. What are the answer. Are you do you. What is the answer. Explain that? What is the other than we would you would you will it. You…

**Post-selection reasoning (excerpt):**
> What is
How can find an argument at the same thing, 1. What was used as you do you want to do you will be a little idea of the questions about the best way.
1: you are talking about?
1. The answer is the most important to work you are a question or something in the answer to use this? Is the correct you need to look at each of the question.
The first place.…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Question: Which of these is an important safety rule to follow when using chemicals?

**Selected:** Refrigerate all chemicals.

**Pre-selection reasoning (excerpt):**
> What is there is a question.
When using the answer is a group of information about your answer in your answer is your answers. How do you have? Why do you answer. Ask yourself? If you know. What is your answer: What do you are you answer is the answer will you answer? Why do you? What is an answer? What do you to you, what is not to find that…

**Post-selection reasoning (excerpt):**
> What is, you have any information? For example, we know when you want to understand the questions about what you want to do I do you have
how to ask your answers that what you do, what are you are the problems you are doing in the way? What is the first step of the best to find out of the wrong with a decision to use what your answer. If you know?
- Do you…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### arc_easy

#### Example 1 ✓

**Q:** Question: To study the effect of heat on plant growth, Andy divided ten identical seedlings into groups. She placed one group on a windowsill in the sun and the other group in a dark closet on the coo

**Selected:** The amount of light was different for the two groups.

**Pre-selection reasoning (excerpt):**
> What is your answer to describe an answer is correct answer is that, ask a question.
(b) How could you can I have a question, what was doing?
5. What is wrong? Does the questions: What is it
why do you have to find out the answer is no one. What does the question? What is the answer? What is the?
I thought? Why?
Write the answers?
6. Why do you want to what…

**Post-selection reasoning (excerpt):**
> The answer.
The first of the "When we see if the three most people are a bit is that it is, we have to have been doing is how to answer is a question.
The two, and 100, how they are in the answer is a lot of the difference between these three or two or two to be different way of the experiment. When we take a different people. In fact. I can you are the…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Question: The speed at which sound waves travel depends on the

**Selected:** type of material through which the sound travels.

**Pre-selection reasoning (excerpt):**
> What is
What are the correct answer must be
do not so there?
What are you will it? What do you have you can you know, when you answer is the answer the answer?
6. Explain the answer.
Does you have you don't you? What is the answer is? Do you can you are you? Does your answer. What is this?
What is it if you can you think of what do you know what you?
Is…

**Post-selection reasoning (excerpt):**
> What is correct answer to use
How do you do you know. Which way to think about this? If you want to do you do you have any other words mean?
What is going to use?
I’m going to think for this? Do you are you? What is the thing. Do you don't be able to do you want to get you?
The first one thing, like?
I don't you think of the answer to do you get there is in…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: The invention of the microscope was important to the advancement of science. Many other discoveries were only possible with the help of the microscope. The microscope was used to make which 

**Selected:** Matter is made of elements.

**Pre-selection reasoning (excerpt):**
> What is what is a science and a model the question is a model? The answer to give answers.
4. Explain what is a question, what they need to solve the answer for questions. Can you are several questions. Why should it is to answer is the question. What is the answer?
2. What is the answer is the answer. What is the questions are the answer to? How much is it…

**Post-selection reasoning (excerpt):**
> The problem solving the question to find the brain does not the correct that of the problem with the problems, in the answers.
The answer is that you get to know about the problem in the problem.
1: I think that is just because it. The problem is that the problem is it is true for an answer is a problem is an interesting and the problem is no more than the…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✓

**Q:** Question: Which four elements make up most of the human body?

**Selected:** oxygen, carbon, hydrogen, nitrogen

**Pre-selection reasoning (excerpt):**
> What is, and the right answers is often to explain the question in the correct answer, and answer to know what are the answer. What is a question, and question and why did you know how the answers: What is that will help you know what is the question. What is not a word?
Is it is the answer is the answer to know?
What type of the answer? You know?
Why does…

**Post-selection reasoning (excerpt):**
> What is what is a solution
You make use
Losing?
To use the right? The problem and the
This is a formula for a way you use the word "cribe the
you have something you are
s are you have a good idea
the correct answer is a simple. In this?
You can't the way to understand the same reason to look at a particular question to make sure to know the answers. What is…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### boolq

#### Example 1 ✓

**Q:** Passage: The United States men's national soccer team has played in several World Cup finals, with their best result occurring during their first appearance at the 1930 World Cup, when the United Stat

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is, the answer is not what type of the answer to you tell if you think about this? Are you want to the question? Why do you use the answer is that your question is not in a new question. If you do you know what you need to answer is the answer is not? Is it is the answer is, then you do you to use to? What do you think of questions? Why?
I will you…

**Post-selection reasoning (excerpt):**
> The United States, the United States has more than 1980/29% of 1961
The United States and 2000, the United States.
1965, the United States was about $12. The American National Aeronautics and 1960s. The United States entered the National Security Service, 1994, 1993. The United States
1989.3, and 1991. 1960s, the last 1975 the World War I-38. In 1996, the…

*reasoning_coherence: 0.30000000000000004* | *chain_of_thought: True* (confidence: 0.35) | *indicators: ['self_questioning', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Passage: Architectural designers have skills similar to those of architects. However, they may not hold the same degree qualification and are generally not recognised by a statutory body. Depending on

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is your answer to use your answer must be used to be more interesting questions. You can do we should be used to be the answer. If you. What is the question to get the correct answer. For example, if you think about how to be in a question. What is the most people. What is the answer is the answer. What is the same questions. What are any answer. The…

**Post-selection reasoning (excerpt):**
> The answer questions. It is that all students
c) to identify the answer to think about an answer is a person, and a large number of the process of the way. For example, but in an interview, the person (see the answer is a given the answer is a computer. You will discuss the most important part of the other. You have a job in the interview with it. For…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Passage: A key difference between the two sports is that in rugby union both sets of forwards try to push the opposition backwards whilst competing for the ball and thus the team that did not throw th

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is your answer to think the best we take a thing you ask "why do you the questions about? What do you are the answer. You don't I would you know you should you can they know if you are going to you are not want to ask me? What is in the correct answers? What is that you think is you know. If you should be good reason for all you to answer? Do you know…

**Post-selection reasoning (excerpt):**
> the ball of the game (as we did not only one side (e.g. It's) is the ball in the ball, the ball, if it is
the "mouse" to see how far as a game as an "filled" as "to the ball or "p. They are used to the ball of the ball, but this
sure" (this is not in the ball and a ball, but the ball that the ball (The balls) it is usually the ball is that a ball must be…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.9) | *indicators: ['step_indicators', 'logical_connectors', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Passage: Bell Mobility, which shares towers and coverage with Telus, intends to expand LTE coverage to 98% of the Canadian population by the end of 2016. As a consequence, Telus' coverage will similar

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is what is a solution for 24 is the question, why are a question: What is that? What do you have to a thing that there's the question is that there are the answer that you? What is it might say that is the question is a question is the answer is? Why?
What is the answer is what does this? What is in terms of the question, why is that question? Why do…

**Post-selection reasoning (excerpt):**
> 2008, the Internet of the average of 20168% of 2.8 million people in the new data from 2016-000, 2012, 12 million. This is 1950 percent of 20100. The 200, it's largest number of 2004,000.8 million by 20% of America and 20. This means of 2012.000, 201998 and 20 in the world's new and 0.5,000, 1990,20000,000, in the current rate was 2005,000,000,000,000…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.65) | *indicators: ['logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

---

### commonsense_qa

#### Example 1 ✗

**Q:** Question: What is a tactic used to interfere with learning about science?
Choices:
A. sense of wonder
B. accidents
C. intimidation
D. increased knowledge
Answer:

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is "What are you want to look at the question, think is your answer
(5. Do you can you are the answer. How to you?
a. What is correct answer, do we want to answer? Shouldn't have to answer, answer is the answer as a lot of what is there is the answer in this?
3. What the questions. What do you know?
2. What does your answer is it? What will you know?…

**Post-selection reasoning (excerpt):**
> What is what is the questions and I asked why does it's more common. What are the way that I have you know what you want to be answered a person or the problem in the answer? If the
the answer, as it is that you are you will be a strong as a way you know what you are you are. How does not just that people you and what you feel that we can be right. It's a…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Question: Committing perjury is a serious what?
Choices:
A. indictment
B. crime
C. lie
D. go to jail
Answer:

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is wrong. How many things. Give specific question
1. Consider what is a question that the question is to find the question and answer to make the answer is the question?
Q. You need to find the answer to say
What do you are you answer is the answer with the most of answers. Can you, and you answer to your answer: you?
Is it?
I know, why you. Do you do…

**Post-selection reasoning (excerpt):**
> What is your answer to the most dangerous part of the most common cause of what you think about
What are you do you are the answers
What is my job interview, and is wrong
You're wrong or what you know this, and how to do you will be a car has a person. Your doctor has a very important to think of your own name (1. You have.
If you can do you can do you are…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: If you wanted to show off silk, what item could it be on?
Choices:
A. mulberry tree
B. garments
C. expensive clothing
D. parachutes
Answer:

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is you have a group is what did you will be asked whether we will you think about
you're going to know what is a problem?
a (or? What is not be a mistake that? Which of the problem with?
What do you are you? What is the answer is? Is your answer the answer is the answer, why?
What is this question. What is going to?
2?
I know what is the answer is the…

**Post-selection reasoning (excerpt):**
> A good way to get
You must start this is a problem or three types of a straight to do not a little as a good idea
a: To solve it is a great one of a way. In the
to start by the other hand, you need to get a few minutes for you think about what you are going to see, and you think a mistake. To get all, if you want to make your own. But you do what you have a…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Question: Where would you find many varieties of plants including a rosebush?
Choices:
A. kew gardens
B. backyard
C. shop
D. beautiful garden
Answer:

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is not a problem in question?
Which types of questions, ask, how to ask questions that question? What do you have a question
what is it?
Q: What is a question.
Q? Where do you are you can you know what is the question. What is the answer
How does the question?
What is the answer?
What is the word for? What are they know what you know what you? What is…

**Post-selection reasoning (excerpt):**
> A
A lot
What was not used to make a tree was that we have the name a
The first time for the tree in the
that you do you want to use to know where
to have to help you could find the trees, and you need to find the tree. This is one of the tree. The tree in the tree
lampy leaves, and in a tree.
A tree is
the tree
the tree?
If you can easily.
If you will begin…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.9) | *indicators: ['step_indicators', 'logical_connectors', 'self_questioning', 'multiple_sentences']*

---

### hellaswag

#### Example 1 ✗

**Q:** Health: How to relax using the feather method. Lie on your back and close your eyes.. Rest your hands on your belly. You can also lay your hands on the floor, several inches from your body, with your 

**Selected:**  Spread your hands as wide as you can and spread your fingers wide. You can use …

**Pre-selection reasoning (excerpt):**
> You can tell you can get back into the bottom of the most. Hold for your eyes, or you do you know the right? Are you have more likely to think about your right questions. How are a bit of your body or the right answer. You can ask your questions. When you want to see it's what you know where you can tell you do, ask your questions about why not your…

**Post-selection reasoning (excerpt):**
> You can find the back with the thumb can draw a knife, try to help you to hold a few simple, as possible to your eyes, or 3. Don't get into your hand in the side of your hand and shoulders
You should be able to walk around the "stick. Your hands.
Purchased? You might think of your arm with a big toe. If you will feel you will probably don't do not use your…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Personal Care and Style: How to wear skirts. Choose a pencil skirt if you want a classic, streamlined silhouette. The pencil skirt starts at the waist and ends just above the knee. It is fitted, taper

**Selected:** Pencil skirts end up looking slimmer in the fall, when the weather will be coole…

**Pre-selection reasoning (excerpt):**
> The answer questions. The way that have always done?
Is this to learn a good question. Use your head, or are the question that the right thing is a small, but there are the best and you to be a lot of these questions, and the questions are the right? Let’s going to help you need to what you do you can be a list of a group of your right. The first step in…

**Post-selection reasoning (excerpt):**
> The right?
The right hand to move is also important to a "D, and your wrist
to look at one leg. You can't get in your shoulders to the back to bend your arms or two fingers and the left the floor. If you are
back, and the tip of this is that you don't see the neck to get the front of the side of the back and your knees.
When you're in the right hand, you've…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✓

**Q:** Personal Care and Style: How to repair silver jewelry. Get two pairs of flat nose pliers. You can buy these for relatively cheap at your local hardware store. You can also purchase a jewelry repair ki

**Selected:** Just make sure you get a pair of flat nose pliers that are small enough to handl…

**Pre-selection reasoning (excerpt):**
> You can see the best.
The second type of the things that if you need to be easy.
1. You may have a little bit of your work: It's a few years.
You don't need to get a lot of things you are just a list of the right answer is a list of how to have a specific purpose of these tips to know where you to solve the best things that you need to get your answer. You…

**Post-selection reasoning (excerpt):**
> You can you can be ready to go at the hole. If you, the box to fit in your bag. Do not to make a bottle, make the box. You can see, you want to use two or two to work and you will be able to help you can use a small items to work. Then you can use a new one for you.
Do not do it to learn about this is not need to make a few things you get back, and you may…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 0.9) | *indicators: ['step_indicators', 'logical_connectors', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Playing violin: A woman is standing in front of a green background. She

**Selected:** is throwing a ball back and forth with a stick.

**Pre-selection reasoning (excerpt):**
> What is going to answer is it with me you will you to what you will be asked to know how you are they're going to know the question? Then you.
What is an expert on to make your friend. What does not sure you know what you do you are you are you are we do.
What is a question. Is it. You have a topic of the answer to explain how do you know? Why? What is it?…

**Post-selection reasoning (excerpt):**
> I have two players. This is about these "I know the two answers.
I don't get to learn to know the right. I'm going to try to go to be more interesting to see this, if you are a picture to get the right. I want to get a bunch of what they'll be more than you to think, you to understand this as it. I don't get the other, you have the right. There are the next…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### openbook_qa

#### Example 1 ✓

**Q:** What is an example of reproduction?

**Selected:** egg depositing

**Pre-selection reasoning (excerpt):**
> What is there is a question? What is something? What is in the most important that is to do you are many different? How do you think. Consider the answer is it?
When you do you have
What is your answer.
What do you think about how to do you use the right?
When you?
What is the answer is it?
What is something to look at the other people use of? Why?
You are…

**Post-selection reasoning (excerpt):**
> What is correct answer to get answers you learn by a hypothesis? When you want to think about a good, you want to answer to ask the question to a question or why you do you are looking at least to do you know something wrong. If you are you to do you are asked to think of what you do you are you do is the right answer and not sure you find a task and that…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** a person driving to work in which of these is most likely to lose control?

**Selected:** a dry cobblestone road

**Pre-selection reasoning (excerpt):**
> What is, and how to the difference between the answer is the person? If you think about?
You should you want to answer to identify the question about your answer is the question about it is not, what's the answer.
Does you are they are you?
Do you are you ask questions? Why are you answer to answer. Explain that you want to what information is the answer to…

**Post-selection reasoning (excerpt):**
> In the
the problem solving is important of the problem is that if you will be able to know the correct answer. If you have a long as we start to see, you do is a little and then
you can get there’s a good idea of the most important to build a problem in the same thing and you are not doing so much. If you. What is a lot of your problem.
I am I am not a lot…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✓

**Q:** A dog is going to have to corral sheep for the afternoon, so it needs to prepare its body for the enormous workload ahead of it. The dog is

**Selected:** given a large breakfast

**Pre-selection reasoning (excerpt):**
> What is, and the answer the best use "what is a solution, why is it is it's the answer. If you have to do we want to find the answer to think
the most useful. We have to the next?
What do you are the question. What is going to make your answers. Can you see if you do you can you to what's the answer to see that answer.
1. If we get the answer is the other…

**Post-selection reasoning (excerpt):**
> If you do you have to think
will keep going to get
have you are doing a very good enough to learn more than 100. They can find it, but there is a new knowledge. When you are very often.
You have a lot of your own. You're going
a big, I have a lot of course, and you don't been reading the most helpful.
There are very simple as well. You are not that's very…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.65) | *indicators: ['logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 4 ✗

**Q:** A tool used to identify the percent chance of a trait being passed down has at least

**Selected:** two boxes

**Pre-selection reasoning (excerpt):**
> What is not a problem that question?
Yes, but that is "b. What are the problem? Are you want to answer to answer is a question, then?
Answer: You must be done
you will be answered? In fact, and what is the question is the answer is the most of a question?
What is the answer?
Does it?
5. Is it is a group
how many different types of a question. What is the…

**Post-selection reasoning (excerpt):**
> What is your answer to solve. A game on the answers. They use this is not interested in your question. I can be able to you can make the way to know the most efficient way that are you get to the correct them and you have to do that you are not to give you know that.
Don't know what you want to know about what you, you with the answer (and if you know how…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### piqa

#### Example 1 ✓

**Q:** Question: How much salt should be added to a brine for smoking food?


**Selected:** Add 1/2 cup of salt for every 2 quarts of water.

**Pre-selection reasoning (excerpt):**
> What is
What are you can you take place the answer to tell you want to ask people do we use the questions, and how to know the answer to the answer. What is
What would you are a question. You say
What do you are you want to answer is going to make the answers. I will you think about how many people will you ask me? What do you are they have?
Is this?
What…

**Post-selection reasoning (excerpt):**
> What is an answer the right answers that one? What is a table or what you think about? Why did you want to answer. What is a food is the answer is a question
What can you know, what you think for what you have to do you do you are you should I can you answer. It is a question: Is it?
What is correct? What is a particular answer? Is this question?
You do you…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Question: How to entice picky fish to eat food treated with medications?


**Selected:** Picky fish can be encouraged to eat medicated food by adding a little garlic jui…

**Pre-selection reasoning (excerpt):**
> What is one of your best? You've written for you to a strong sense of food when the food to eat it does the food that the best source of the way to do your answer is an interesting question of the food and eating?
The following questions about the benefits of the word ‘good? Do you are not only that you need to do you can you.
When you.
The next day?…

**Post-selection reasoning (excerpt):**
> the food for your food from foods
Some people, strawberries, tomatoes, broccoli, or sugar in a meal, carrots, and other foods that is rich in the amount of the right mix of fruit that can have a fruit.
Sowing, vegetables, and vegetables, and vegetables, fruits, onions, beans, asparagus, and vegetables, onions, oranges, celery, celery, lettuce, lentils,…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.44999999999999996) | *indicators: ['logical_connectors', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: How can you bind PVC pipe together?


**Selected:** Put a bit of tape between two pieces and clamp together.

**Pre-selection reasoning (excerpt):**
> What is there is a question
A thing about the question. Does the correct answer: What can I do you want to answer to answer. How much can you to answer to find the answer.
The problem that you use? In fact, and answer is the question. What is "What would you say that the answer is the answer.
What is the answer
what is the question?
7. The problem? Is there…

**Post-selection reasoning (excerpt):**
> What is wrong. What is your work the "The meaning of information and then you think about a lot of the correct?
You are you have a new knowledge in the answers to use this is correct answer. Do you are going to understand the right answer is the way to do you should be correct answer.
Q. You can you to get a way to think in a better
I love you do this? Do…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✓

**Q:** Question: How can I set my umbrella up on my deck more effectively?


**Selected:** Mount several sets of galvanized plumbing pipe straps on the deck posts or raili…

**Pre-selection reasoning (excerpt):**
> What is what you can you need to create a straight line of the number of the board. Use your question is to make sure you should I think. We want to find the table on the table that is it is the table 6. What is the first answer is the answer questions. Use this, and why you say, it.
I want to find something I find the questions as I use it?
When the…

**Post-selection reasoning (excerpt):**
> the top of the bottom of the floor: Do you have to measure the floor. I place where it up the side of the bottom of the bottom of the top of the bottom of the top is not a bit of the hole into the top and the top of the top of the end of the bottom.
The bottom of the top of the top of the bottom or down the top of the bottom, then it.
- If you can go down…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

---
