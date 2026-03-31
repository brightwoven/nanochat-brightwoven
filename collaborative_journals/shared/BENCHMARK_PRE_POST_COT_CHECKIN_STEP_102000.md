# Benchmark pre/post reasoning and chain-of-thought check-in

**Step:** 102000 (run finished training_20260311_212121)

Aggregate stats and **randomly sampled examples** from benchmark reasoning runs. This is the **post–long-run** check-in; compare to `BENCHMARK_PRE_POST_COT_CHECKIN_STEP_100000.md` (100k baseline) to see if the reasoning-prompt update ("explaining not just asking", plausibility score) helped. CoT patterns across runs (including 102k): `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`. Pre-selection = reasoning before answer; post-selection = reasoning after answer; Coherence = internal consistency of reasoning with selected answer; CoT = chain-of-thought detection.

---

## Overall metrics

| Benchmark | Accuracy | Pre len (avg) | Post len (avg) | Coherence (avg) | CoT % |
|-----------|----------|---------------|----------------|-----------------|-------|
| agi_eval_lsat_ar | 22.61% | 3946 | 3598 | 0.39 | 100.0% |
| arc_challenge | 25.60% | 4003 | 4051 | 0.55 | 98.8% |
| arc_easy | 28.40% | 4008 | 4125 | 0.52 | 100.0% |
| boolq | 48.60% | 3957 | 3703 | 0.38 | 98.2% |
| commonsense_qa | 17.00% | 3958 | 3865 | 0.39 | 100.0% |
| hellaswag | 25.20% | 4081 | 3965 | 0.76 | 99.4% |
| openbook_qa | 23.00% | 3986 | 4138 | 0.51 | 100.0% |
| piqa | 51.40% | 3981 | 4051 | 0.65 | 99.0% |

---

## Random examples (pre → post, coherence, CoT)

### agi_eval_lsat_ar

#### Example 1 ✗

**Q:** Passage: A detective is trying to determine the order in which a criminal recruited seven accomplices—Peters, Quinn, Rovero, Stanton, Tao, Villas, and White. In addition to discovering that the suspec

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is this question. Do you need to your answer is a test are a question that you do I do you do you are the answer to be in your answer and how to think, and then be able to be an answer from an answer is the answer. Then, and so is the first, do you. What is the answer the answer is to find. Is it? Why does your answers, but is to be wrong. You are…

**Post-selection reasoning (excerpt):**
> "I thought it is a good question a student was on the best off and the right on the other three of the three of the two hours of the following the answer is a little over the
c) that the 3 - that the
the first one point of the best.
The two questions asked to have to the first and that the second of the three
with the other's a 3: The two of the first three…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Passage: A corporate manager is selecting employees for a research team. The team will include at least four employees, all from among the following eight: Myers, Ortega, Paine, Schmidt, Thomson, Wong

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is
5: Do not in it is the question: Are you want to know what they will you are there is the question is a problem that is the answer is a particular set of information to the first, and you answer in the problem. What is a question. What is the right. How do you are you are you want to ask you. When you may be the only the problem, but the questions…

**Post-selection reasoning (excerpt):**
> The first thing is the
inclabling, and the answer is, the same as an object
the best one of the group of a different in the problem with the problem that the problem: "t. The group was, the same as a new job of the other and the one is true, we are the other is in the one of the second of the other, I think it is, that it's a good and the first question:…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Passage: At a concert, exactly eight compositions—F, H, L, O, P, R, S, and T—are to be performed exactly once each, consecutively and one composition at a time. The order of their performance must sat

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is correct answer to determine a way to take a question. (not all the question. Is there are the first one is a question, you need to find the answer to make sense of these questions about, and the answers from this question, and the answer. What is the answer is correct answer.
Consider the answer is the answer the answer. The answer as if you use the…

**Post-selection reasoning (excerpt):**
> The second step is a C in the score you are trying to write a second, 1.
-5. (B, 1. 8: 150.3. 6. A third and 4 for an average score is the B = 1.8.2, B is 1. 124.2.7 are all the four times you will be able to 4 and 1.5. (9, 452,4. We are not a function in the highest score of 1.13.2.
You have a non-5.6/4.3.1.3.5.1.5.5
(1.2, a 1. 2, B2.5.6.2.7, 9, 2 (1. What…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.44999999999999996) | *indicators: ['logical_connectors', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Passage: A concert promoter is filling the six slots at a benefit concert. The slots, from earliest to latest, are numbered slot one through slot six. The slots will be filled by six bands—Uneasy, Veg

**Selected:** A

**Pre-selection reasoning (excerpt):**
> What is one of a set of the end of the question: Which of these questions that is
1. What is the question. What is a function with the question is the answer is the answer is that?
The question that they all the questions are the answer is the answer is the answer in the answers. Is it is the answer in the question, why a question is the question has the…

**Post-selection reasoning (excerpt):**
> The first and the same is that will allow the 5, as a few minutes.
C (1, the 100, 10, B. The last 100, 2001: In the 3D space,000, 6.5, 1
(4, 1.5x 100.8 m
a,000, 3 10000.5,000 (A.9 of the two (12-inch, 1,000.000,000.000.
You have a total of the 5 mm from the original (0) 1.3.6.7.1.5x4, 1.5.6, 100.5,000.9,000,000 (1. 2.000.…

*reasoning_coherence: 0.30000000000000004* | *chain_of_thought: True* (confidence: 0.5) | *indicators: ['step_indicators', 'multiple_sentences']*

---

### arc_challenge

#### Example 1 ✗

**Q:** Question: Which renewable resource is generated by air convection currents?

**Selected:** fossil fuel energy

**Pre-selection reasoning (excerpt):**
> What is you are the answer? The number of the question, as a new questions are the difference in a question.
In the answer is the question that the question to answer is the question is, or the answer. What does quantum state of a question is the question. What is there is?
1. What is the answer is the answer. What is the question that is the question? Is…

**Post-selection reasoning (excerpt):**
> What is
We have a simple? There are going to think this and we are a process in your problem is an important to be a problem, what we get an answer. So is a new question, because you are not getting your answer to ask questions. How do you are questions. I can make a good question. It is an answer is a very often wrong. For example. It’s why it? Is the…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Question: Which physical features are part of an animal that would most likely be classified as a reptile?

**Selected:** scales, moist skin, and fins

**Pre-selection reasoning (excerpt):**
> What is, and what about? Which
are? What are not. Is it? What is it? What do you think of the answer? What do you will you are you?
What are you are those questions? Do you do you are you think about?
What is the answer is?
3. What are you think about?
2. What do you use the answer is it comes from the answers. What are they are you?
What is my life? What…

**Post-selection reasoning (excerpt):**
> What is in the problem.
You've thought this is the problem for my mind is to measure up to answer is, or a good enough to do. Why do you know the way.
What about?
You will be a question on? What do you are you will be a topic (or your questions in the following questions. You might find a good at the information in the answer to determine whether the…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: In order to compare the results of an experiment among different groups, each group must

**Selected:** start the experiment at the same time.

**Pre-selection reasoning (excerpt):**
> What is, you have to find the problems or not using a set of your answer.
Consider the questions
What do you have a question is a question is the answer. What is what is correct answer is, what is that what they are they are you answer to answer. What is the right answers, and do you answered. What is the answer is?
Why are you answered? Give the…

**Post-selection reasoning (excerpt):**
> What is going to do you know it means.
This is the wrong.
1. It's just to find the answers are the question that you have to predict the
the correct answer in the right question, so that you will always
the answers. You can answer is the answer you are trying to use the right answer. You do is to find the answers? (not the answers (a) to do this. The…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Question: Which of these is an important safety rule to follow when using chemicals?

**Selected:** Refrigerate all chemicals.

**Pre-selection reasoning (excerpt):**
> What is there is a question.
When are you will you think I give up the correct answer in a decision. The answer is a question, you? Why do you will be asking what you will help? (or 105. What do you are you can you are you, and do you. What is the answer. Ask them?
You have?
- Are you use your answers? Do you think you think of questions. How do you ask the…

**Post-selection reasoning (excerpt):**
> What is important to know it comes to remember that you will be honest in an answer questions. I think and what I will be able to know that you see you. What is wrong and what we think that? What is it really good to be afraid of the way to do you?
I will have
it is a good idea for me to get a mistake you? What is the
the thing you think that is that you…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### arc_easy

#### Example 1 ✓

**Q:** Question: To study the effect of heat on plant growth, Andy divided ten identical seedlings into groups. She placed one group on a windowsill in the sun and the other group in a dark closet on the coo

**Selected:** The amount of light was different for the two groups.

**Pre-selection reasoning (excerpt):**
> What is your answer to describe an answer is? What is that if you can you want to explain how the answer? What is a question, you answer. What is the question about a question.
4: "What is it: Can you are you think about it? What is the answer.
You don't you are you? What is it?
What is, do you find a?
3. You know what are we will you do you can a question.…

**Post-selection reasoning (excerpt):**
> The experiment in the two parts: In doing and the results are you take advantage of the field that is a group.
I have to explore the two, and the right answer. They should be done? Why would be able to tell a group, and the right?
The answer is right answer in the three questions: What is the problem.
1. How could explain how to what the one is that we know…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Question: The speed at which sound waves travel depends on the

**Selected:** type of material through which the sound travels.

**Pre-selection reasoning (excerpt):**
> What is correct answer to use it does the answer is the question of the correct answer, correct answer to what is it. What are the question is. 1. What is the question. Which question, if you are they use your answer to answer is the question. What is there is? Is this question?
What is the answer, why?
2. A problem?
What is. How is that is a question?
What…

**Post-selection reasoning (excerpt):**
> What is in the question you will be interested in the answer to see it, and why you need to the answer.
6. You know how you answer. What is the question you want to find the answers? What is that in an answer to answer is the question. What is going to find that I say "What is the answer the answer. What is right?
Well, you don't a question? Why?
You are…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: The invention of the microscope was important to the advancement of science. Many other discoveries were only possible with the help of the microscope. The microscope was used to make which 

**Selected:** Matter is made of elements.

**Pre-selection reasoning (excerpt):**
> What is what is a
a question I've been discussing the
how can you know what they will you have
are the question. What are a story that
to the answer.
What are questions that I think about how and answers. Why do you ask them? What is wrong? Does the answers. What is the answer is? What is a question in answer is the question?
1. What does a question is the…

**Post-selection reasoning (excerpt):**
> The answer in the question was able to detect if you think about the following are the answers to solve this way to make sense of the problem, the solution. The more than the right one of what happens to get the problem of the solution to understand the problem. Why do you are all the problems and to get rid of the problem? (a. If you're a problem is a test…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✓

**Q:** Question: Which four elements make up most of the human body?

**Selected:** oxygen, carbon, hydrogen, nitrogen

**Pre-selection reasoning (excerpt):**
> What is there is a little about energy by:
1. How can you want to make sure how many questions about it?
What are you have to explain how to get the answer
Why is to find a way to describe a formula that you have a question and what is the answer with the problem, why? What is the answer is there is a question and a answer. What is how do you? Is the…

**Post-selection reasoning (excerpt):**
> What is
of course, how to predict the most important to solve the
the answers are going through your answer, what you can you have a word or more likely to do you will be
You have. What is to tell them to know what you? Are you are you.
What's not only, how to say, and
you think about yourself that they are you think or how much more. In other things you…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### boolq

#### Example 1 ✓

**Q:** Passage: The United States men's national soccer team has played in several World Cup finals, with their best result occurring during their first appearance at the 1930 World Cup, when the United Stat

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is no one thing I want to decide. What is a specific problems? What was the first thing, what do you have a question, what does this question
What is you want to ask about? The question is it should it? Why do you?
2. What is in the right?
5. What is the answer is this?
4. What is you agree with? You know?
2?
I know what is the answer is the way to…

**Post-selection reasoning (excerpt):**
> The United States, 1950 and were awarded the 1979, in 1930 in the 19500, the United States.1% of the United States (in 1963.
(2,000.
1990, 1991, 1940, a new federal government of the United States.
1989,000 votes) and 19400 to 1974.
20000,000)
1960s-60.
11, 19000)
1981, the U.S. The total of America
1965,000, the United States was 1965. The United States,…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Passage: Architectural designers have skills similar to those of architects. However, they may not hold the same degree qualification and are generally not recognised by a statutory body. Depending on

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is your answer to your problem that this
You should you must be answered. How do you can be a particular idea?
You know how you should I don't want to get an answer? Does your answer to help you find an answer to a question to write a question. Use the best? If you answer to question. It?
If you can you?
- What is the difference in a question? Do you…

**Post-selection reasoning (excerpt):**
> The answer questions. What is an interview has a question and a list of what is that you may have to be asked to be able to perform the correct, and if you can be made to ask yourself to understand the answer.
To understand the problem. The answer is a problem. Can you know that is a list of the answer for what the answer is the job? What is the…

*reasoning_coherence: 0.30000000000000004* | *chain_of_thought: True* (confidence: 0.85) | *indicators: ['step_indicators', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Passage: A key difference between the two sports is that in rugby union both sets of forwards try to push the opposition backwards whilst competing for the ball and thus the team that did not throw th

**Selected:** no

**Pre-selection reasoning (excerpt):**
> If you need to be more important part of the question is that will be answered, we look at all? What do you are you think of your answer to think this question, or questions. I'm sure we have to the "what is that you are you want to be looking at the most people? What is that you are we need to get a question or answer. Are we make your questions that the…

**Post-selection reasoning (excerpt):**
> the game in the ball
and in the correct answer to get this approach
the way. A game and the player. The player in the ball of the ball will be able to use the same question. What is the player makes them to be a game. I have a fair game. In fact the game. The game is no time is the player must give a short, and try to get it was to make it is a player to…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.44999999999999996) | *indicators: ['logical_connectors', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Passage: Bell Mobility, which shares towers and coverage with Telus, intends to expand LTE coverage to 98% of the Canadian population by the end of 2016. As a consequence, Telus' coverage will similar

**Selected:** no

**Pre-selection reasoning (excerpt):**
> What is your question, is not? And while the question, or you think about your question.
How many people do you are you want to the first? What is the answer questions: What are there's right?
What does what? What do you are you do you are you to know, but to consider this question is the answer.
What is a question in my question is it for your questions.…

**Post-selection reasoning (excerpt):**
> 2013, the last two other experts of the American military support with 2016, a number of the first part of 2002.2% of the 2013, 12 million, as the 1982.
The new generation of the largest and 2003,50. 2012, 2013, the first 2003, 20000 million passenger vehicle was 1% of the last 2006, 2017:19870 units, the 4. The American, 7,000, and 20. The United…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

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
> What is correct answer to
a. Make a question is a group of your answer: What is it, and the answers to be to do we think what is what is a question that you do you think and what you know a mistake. You are you answer is the answer. In this problem, ask questions
What is the answer?
3. What is right?
The answer to tell us to be wrong?
You have to answer to…

**Post-selection reasoning (excerpt):**
> What is, and what's why
that, why?
The meaning of what is the result?
A few examples can you are the process
What is why we will be the answers?
What are not what? What is it.
A good question is the right? What is the main thing about? Is it is the answer is wrong.
What is it is you?
In the question the
Why does this question, and what is it is the…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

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
> What is you are the answer the answer about the answer is a simple question that you can you do we ask questions that you are the answer to be right?
How do you know, as a test that the answer is the answers:
You are you are you? Are you are you
What's what?
What is the answer. What is your answer to think we ask questions. You tell me. Do you think? Do you…

**Post-selection reasoning (excerpt):**
> What is your answer to find your friend can ask about the problem for answering
the wrong. How does you are trying to be wrong.
Now that you, you're doing something about how to think. If you have a lot of thinking about what you are you're going to do you are the right. You do you are you will help you do you need to learn to write your responses and ask…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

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
> What is not a problem in
trigor "Hints as a word
is a lot. Why do you think about what is the question?
10. I want to make you know
why? (or a good reason
what does it is the question. What is in the most people can you can you. What is you have a problem and think. What is it doesn't the answers.
3. You want to answer is? Did you have a game and you…

**Post-selection reasoning (excerpt):**
> A good and
the same, if you ask, you have all the other people do you get to
the same time to be aware of your name for the question: The most efficient way that you can find out of
The most important things that you think you are
fitness to find that your own
the good
trained, and the
b) Is it's hard, because the other hand. If you are very important to…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.65) | *indicators: ['logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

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
> What is there are the difference between the topic is the question, do you want to ask questions to do you have your answers. How do you are a statement and your answer is not only one, do we should I'm a statement, and how to answer. Use the answer. In this, but there are a question. What is
the answer to what
to have a question with what the answers, ask?…

**Post-selection reasoning (excerpt):**
> What is one of a group of the 400. What makes your questions about what is not to learn to answer the answer to think you have any of the correct answer to learn?
2. In a tree, you know something. What do you have a new questions. What is a new, I used to do you think we will be able to understand a little?
c) Is this is to be?
1. What is a question: If you…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### hellaswag

#### Example 1 ✗

**Q:** Health: How to relax using the feather method. Lie on your back and close your eyes.. Rest your hands on your belly. You can also lay your hands on the floor, several inches from your body, with your 

**Selected:**  Spread your hands as wide as you can and spread your fingers wide. You can use …

**Pre-selection reasoning (excerpt):**
> You can tell you can see that you ask if you need to talk to help you know what you can get a list of your answer in your answer: Does your feelings about what you find a new skills to a list of what you need to help you to know if you to your first. Be careful. Go to help you have a lot of the answer for any questions. Find a "You may want to talk about…

**Post-selection reasoning (excerpt):**
> You can help you are doing your arms move you're being used to sit still in the whole family.
This is your legs, you're about the left to use your shoulder and down.
You need to see and your legs.
A great way, and you know that you are wearing a little. The back. When you are feeling
Your ear for your hand movements of your spine and
Pause and back, the…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 2 ✗

**Q:** Personal Care and Style: How to wear skirts. Choose a pencil skirt if you want a classic, streamlined silhouette. The pencil skirt starts at the waist and ends just above the knee. It is fitted, taper

**Selected:** Pencil skirts end up looking slimmer in the fall, when the weather will be coole…

**Pre-selection reasoning (excerpt):**
> what you to the same for yourself that suits your name a little
Tension. A book on a chair, or is a little more than the following page. Choose a group of the right hand or two.
4. If you know what the last name, if you are you use the best for you are in the next to think the bottom of the other thing in the table, for you should have an answer, the answer…

**Post-selection reasoning (excerpt):**
> The same direction. You know it up their right away from the sides of the right? To avoid any problem is important part of your head and you don't use and the right hand. You need to get an answer. It isn't have the right. You don't have to know what's going to put on the right. They should be able to use one way to work.
There is going to do this.
If you…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✓

**Q:** Personal Care and Style: How to repair silver jewelry. Get two pairs of flat nose pliers. You can buy these for relatively cheap at your local hardware store. You can also purchase a jewelry repair ki

**Selected:** Just make sure you get a pair of flat nose pliers that are small enough to handl…

**Pre-selection reasoning (excerpt):**
> You can see if it?
It's one should be a little different techniques and you will be more information and you want to do it to be a better. You must be a list of the first be done a good idea for getting it. The answer is a problem. You can have a list of course, I'm not to see a little bit of the next, you've been around for the most people and your answer.…

**Post-selection reasoning (excerpt):**
> What is too much as long.
What am so you want to the mirror the right, you know the
You are made of your thumb. If you are very, you are looking for your shoes are going to do not too
I have the right. You don't have a way to see how many people will be able to have some of your next to keep up to start with 3. I will have to be able to have a pair for you…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 0.9) | *indicators: ['step_indicators', 'logical_connectors', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** Playing violin: A woman is standing in front of a green background. She

**Selected:** is throwing a ball back and forth with a stick.

**Pre-selection reasoning (excerpt):**
> What is going to answer is not so as soon as a question in the right answer.
Which way. A question
3. How do you have questions for the answer is a question
What are you think we can you know this problem is that you are you do you are you find the most likely to
1. What is wrong with your question, the information.
In the question from? Why are they…

**Post-selection reasoning (excerpt):**
> Do you do you have a new thing from the question and the "task the other person
you get a new game. The term is the "Yes, we are not you'll be sure. It's the right. Why?
You have a lot of the right answer is
the wrong way. You should be a good and what you will be surprised! A well. If you know how many things that your answers. You may be good one you have…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### openbook_qa

#### Example 1 ✓

**Q:** What is an example of reproduction?

**Selected:** egg depositing

**Pre-selection reasoning (excerpt):**
> What is there is a question? What is something? What is not always?
What are you?
How many people?
7. How do you are you to use your answer to make sense of?
Why are
What is your answer: What do you think about? What is it?
What about the answers? What is the answer is an answer? What is happening in the answer?
If you?
You have you know what is the answer…

**Post-selection reasoning (excerpt):**
> What is going to think
You don't your answer is the following questions that you know what are going to do you think about what you have a mistake, and do you think and get to make some questions you think about it up? What do you are the information. You can say, think of these questions about what you can get answers.
You have?
2. There are going to…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✗

**Q:** a person driving to work in which of these is most likely to lose control?

**Selected:** a dry cobblestone road

**Pre-selection reasoning (excerpt):**
> What is, and how to the
in is a game?
I’ve learned in a mistake of questions are you will happen to be important to be an idea
1. What is about the way to do you have a lot of how to be a question. Use the answer to explain the right thing
conveniently, and ask them? What is it as we look at a great thing about it. How is to get to be a question you to…

**Post-selection reasoning (excerpt):**
> Do you want to get in mind in it doesn't want to work by a lot of the
I’m not doing this is to know that the other things that you want to find one of it
you want to do. Try out of a lot of the most of the problem because you know the first step back to do is because I think you have to take on the world of problems with a new skills, or to do it. You can…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 3 ✓

**Q:** A dog is going to have to corral sheep for the afternoon, so it needs to prepare its body for the enormous workload ahead of it. The dog is

**Selected:** given a large breakfast

**Pre-selection reasoning (excerpt):**
> What is, and the answer
of us all the question
how to think about your question that the question is your answers. How do you have? Why do you? What is, what does you have questions about the answers about it? Why do you answer
What is the answer is you? Do you can you think about this question is to ask a mistake that you question is about?
4. Do you have?…

**Post-selection reasoning (excerpt):**
> the answer.
The question.
I’m wondering if you have to talk about it is to solve it's an answer. The answer to know how you do? What is a good and if you will know how well as a problem
What is that you are you need to do you?
You may want to the way to your answer for a problem?
I do, why you understand what about how much more
How to answer is a good idea…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✗

**Q:** A tool used to identify the percent chance of a trait being passed down has at least

**Selected:** two boxes

**Pre-selection reasoning (excerpt):**
> What is, and answer? If you understand the answer is a statement about it is it is
what do you want to answer. What is a question, then think about the answer will you answer?
You do you are we make it? Do you are you do you are you, and do you. What is the answer. Write about your answer to find one thing. What do you have any other answer to be…

**Post-selection reasoning (excerpt):**
> What is wrong. If you want to work hard to see that's too often, the results you can tell you want to do it. Are there are just what you do you will learn to learn what is important to do is very useful to be able to think and you are at that you know that I'm thinking about the right to think about it. What to find out of your data? Can you. How does this?…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

---

### piqa

#### Example 1 ✓

**Q:** Question: How much salt should be added to a brine for smoking food?


**Selected:** Add 1/2 cup of salt for every 2 quarts of water.

**Pre-selection reasoning (excerpt):**
> What is not a good question and a food can you ask your questions
the answer: What happens if you are your answers. How do you have an answer is correct answer to find?
What are you know, what you think in mind that is the answer is an answer. What is the best to question. The answer is the answer, why does a question for what is the question with? Why are…

**Post-selection reasoning (excerpt):**
> What is an answer the right answers that comes to think about your data from
A new word problem, is a word of the question.
Q. 3. Can you can do you are many reasons. I am not sure is wrong. If you are you will be a question of the most of a question to answer is a question about your question is it can get a question.
Does this? Is this answer.
How do you?…

*reasoning_coherence: 0.4* | *chain_of_thought: True* (confidence: 0.7999999999999999) | *indicators: ['logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 2 ✓

**Q:** Question: How to entice picky fish to eat food treated with medications?


**Selected:** Picky fish can be encouraged to eat medicated food by adding a little garlic jui…

**Pre-selection reasoning (excerpt):**
> What is your diet, is important?
Is it is to the questions because we are a bad. You know what it is a great way to eat and should you? What are your child is it has to the answer is that I do you can you are you? What is a bad for me, because it for you a good and that you? Do you get a good idea that people are some other side effect? Do you are some of…

**Post-selection reasoning (excerpt):**
> I have any other food from other nutrients but because they are the most frequent foods. If you want to keep your meals.
You should be cooked, your brain
When you eat.
7. Avoid processed and healthy food, vegetables will get the best to eat and a healthy food. Choose foods.
3. Add to eat a healthy fats
Some foods are the list of the main foods may also…

*reasoning_coherence: 0.8* | *chain_of_thought: True* (confidence: 0.95) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'multiple_sentences']*

#### Example 3 ✗

**Q:** Question: How can you bind PVC pipe together?


**Selected:** Put a bit of tape between two pieces and clamp together.

**Pre-selection reasoning (excerpt):**
> What is not a problem in this. Discuss the answer is a set of your answer.
Which words? Does the correct answer is a question, what? Why do you? What is not a test that? (or how many choices you think? What is the question is the answer is the right answers?
What is the answer is you?
What is the answer?
6. What is right? Why does this?
Answer: What is a…

**Post-selection reasoning (excerpt):**
> What is correct answer the same problem: We see it is the left corner.
What happens when you have a problem
to do you will be a way you need to understand how to ask questions to find a table, and the data from the answers. You can find the answer. So, if you to test? What is the answer.
How do you get some ideas and if you would be wrong?
If you know how…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 1.0) | *indicators: ['step_indicators', 'logical_connectors', 'reasoning_verbs', 'self_questioning', 'multiple_sentences']*

#### Example 4 ✓

**Q:** Question: How can I set my umbrella up on my deck more effectively?


**Selected:** Mount several sets of galvanized plumbing pipe straps on the deck posts or raili…

**Pre-selection reasoning (excerpt):**
> What is what you are all questions in the end of the question in the problem is a diagram for you will be asked to the question. You have any question? I am not an answer. Do you can use the answer.
10 What is a question. What is the answer is going to find that there is an answer. What is, what you know how important for the answer to see how do you think…

**Post-selection reasoning (excerpt):**
> the hole (or the mirror
b of the box. Then cut with the hole is a string to see the mirror and the top of the top of the hole on the top of the hole is called “A little bit, because I have the hole in the top of the hole or the base and you can you are the hole (which is the hole that looks like a hole in the top and you are going through. The hole, and the…

*reasoning_coherence: 0.6* | *chain_of_thought: True* (confidence: 0.75) | *indicators: ['step_indicators', 'logical_connectors', 'multiple_sentences']*

---
