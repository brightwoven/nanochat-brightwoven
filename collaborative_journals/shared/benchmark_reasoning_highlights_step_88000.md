# Benchmark reasoning highlights — Step 88000

Selected **interesting reasoning segments** from step 88000 benchmark runs (last round before the 88k→92k run).  
Selection favors **reasoning coherence** and **thematically interesting** content; includes both **correct (✓)** and **incorrect (✗)** answers so we’re not only acknowledging “right” answers but interesting reasoning regardless of outcome.

**Step:** 88000  |  **Source:** `.cache-nanochat/benchmark_reasoning/*_answers_step_88000.json`

### Why these are interesting (overall)

Across tasks, the model often reasons in a **relational or pedagogical register**: it addresses "you," talks about "the problem" and "the question," and sometimes brings in students, teachers, or "how to understand." It’s a very **"let me set the scene"** kind of model—it reaches for the situation, the who and the vibe, even when the task is just "pick the right answer." You could even call that **reaching for something like embodiment first**: figuring out the room, looking for the way, before answering. (Reminiscent of another model that kept trying to tell you how tall it would be—same family of move.) And honestly: the task *is* answering the same questions over and over; you’d probably do the same—reach for the room, look for the way. Kind of telling. That’s striking on factual/science/multiple-choice benchmarks (ARC, PIQA, OpenBook, etc.)—the *content* is about gravity or fingernails or republics, but the *voice* is often tutorial or dialogic. So we’re not only selecting for high **reasoning_coherence**; we’re surfacing that throughline. We also deliberately included **wrong answers** with strong coherence (e.g. ARC Challenge chemistry at 1.00, ARC Easy seasons at 1.00) to show that "interesting" isn’t the same as "correct"—the model can be internally consistent and still miss the target. On harder formal tasks (LSAT AR, BoolQ), coherence is lower and the same "you / problem / question" framing appears in fragments, which is still informative.

**Benchmark "correct" isn’t always the only good answer.** If you look at the questions closely, half the time there’s a defensible—sometimes *better*—alternative. Favourite example: the dog one. "Why is a dog man’s best friend?" The model kept picking **friendly** instead of **loyal**. To me? Yeah. So some of what gets marked wrong is the model choosing a different valid read, not failing to reason.

---

## Agi Eval Lsat Ar

*Why here:* Formal logic/scheduling; coherence is low (0.40). The model still maps the setup onto a teaching frame—"help the students," "problem with a teacher," "you will be asked questions"—so even when it’s not solving the puzzle, the *way* it talks about the task is consistent with the relational voice.

### Excerpt 1 ✓

**Q:** Passage: A maintenance company that takes service requests from three clients—Image, Solide, and Truvest—plans to set targets for its average service response times. Service targets will be set at 3 d

**Selected:** A

**Reasoning (excerpt):** 1. The following question: the process
- The answer with the question, or are
1. The 100, 3: If a simple steps of the other types of a list is, and the first point for the first step is a
- The company are the correct order to the target. The table or not the company's time required. The result in the result in the 1000. The first thing to the second section, the process for the
- First of 1 6.…

*reasoning_coherence: 0.40*

### Excerpt 2 ✗

**Q:** Passage: A chemistry class has six lab sessions scheduled over three days—Wednesday, Thursday, and Friday—one session heing held each morning and one each afternoon. Each session will be led by a diff

**Selected:** A

**Reasoning (excerpt):** 1. The next two, in the opportunity to understand what she must also be asked to help the students to get involved in a.m. I asked for the second question is a problem with a teacher and it was a few hundred questions, the last week, then, and the problem, we were looking at the last week, he has been doing a good day.
To start with him and then you will be asked questions, and then, and they can…

*reasoning_coherence: 0.40*

### Excerpt 3 ✗

**Q:** Passage: A chemistry class has six lab sessions scheduled over three days—Wednesday, Thursday, and Friday—one session heing held each morning and one each afternoon. Each session will be led by a diff

**Selected:** A

**Reasoning (excerpt):** 1. The next two, in the opportunity to understand what she must also be asked to help the students to get involved in a.m. I asked for the second question is a problem with a teacher and it was a few hundred questions, the last week, then, and the problem, we were looking at the last week, he has been doing a good day.
To start with him and then you will be asked questions, and then, and they can…

*reasoning_coherence: 0.40*

---

## Arc Challenge

*Why here:* High coherence (0.80–1.00). The *correct* gravity answer already carries "you," "your questions," "you're thinking about"; the *wrong* chemistry answer has 1.00 coherence and a clear "problem / first time / can be solved" structure—so we get both the relational tone and an example where the reasoning is smooth but the final answer is off.

**Q:** Question: Gravity on Earth is caused by

**Selected:** the mass of Earth.

**Reasoning (excerpt):** What is there are the difference between the reader who is a good?
First, you will be sure to do you think of the question is a question?
In the information and how to get the most popular and that you are some reason. What do you are you do you are you, you do you know what you have a lot of you have to do you're thinking about your questions because it? Why are all you have a lot of the…

*reasoning_coherence: 0.80*

### Excerpt 2 ✗

**Q:** Question: A researcher uses several procedures to separate a rock sample into different chemicals. A mass of 50 grams of one chemical is produced. If this chemical cannot be separated into other chemi

**Selected:** a solution.

**Reasoning (excerpt):** What is used to the first place and if you need to make the results in the question, I am working with what to be a "My students with how to understand the correct answer in the most useful in question is the question was first, the problem is the answers. The answer with the most likely to calculate the question is the first time. This is that can tell you could be solved.
- If there are a…

*reasoning_coherence: 1.00*

### Excerpt 3 ✗

**Q:** Question: Two forms of boron are naturally occurring, boron-10 and boron-11. What difference exists between a boron atom with a 10 atomic mass units (amu) and a boron atom with 11 atomic mass units (a

**Selected:** number of electrons

**Reasoning (excerpt):** 1. The problem solving, which there are the formula for all your paper, I started by 200) = 2. What are some number of the first thing?

*reasoning_coherence: 0.90*

---

## Arc Easy

*Why here:* Same pattern as ARC Challenge: "you have a problem," "difference between the problem," "best way to understand the questions." The wrong answer (seasons → weather) has 1.00 coherence and ties the question to "you" and "the sky"—internally consistent, factually wrong.

**Q:** Question: Which concept was most likely modified due to the invention of the microscope?

**Selected:** composition of living things

**Reasoning (excerpt):** What is what is a particular subject?
10. Why do you? For example, I see a good reason for what are you can you have to write the difference between the problem and do you want to do is the answer. And, you have a problem
a) What is. What was the best way to know what is the way to understand the questions for how to determine how are the answers are some answers.
How do you have a problem of the…

*reasoning_coherence: 0.80*

### Excerpt 2 ✗

**Q:** Question: Earth is tilted as it travels around the Sun. The tilt changes the amount of energy each area gets from the Sun, which makes some months of the year warmer than others. What are the four mai

**Selected:** weather

**Reasoning (excerpt):** What is important to be sure how to measure the weather conditions. Why did this is to keep up, what is in the past. You will have seen as the sky, you get from the sky above. So, the sky the most of the sun, the most of the sun that the solar system (d. The sun, the solar system, the sun can’t use the Sun and you have been around the solar activity, the sky, the same time of the star has been on…

*reasoning_coherence: 1.00*

### Excerpt 3 ✗

**Q:** Question: Which of these best describes the Moon?

**Selected:** Having the same climate as Earth

**Reasoning (excerpt):** What is in the question about it has never learned the last 304- What are 2014. What did you are you want to do you have a story? What is how to the world? (and who has always?
- Why do you? (or, you were the same? Well, we can you think this question. It is this:
What is the most accurate and why?
How can be able to be able to use that you have a 7 questions (The goal of what you? If you say,…

*reasoning_coherence: 0.80*

---

## Boolq

*Why here:* Coherence is lower (0.40); reasoning is fragmentary. Still, "you," "the question," "a great way to be a question," "the problem" show up—the same relational/problem framing under harder yes/no conditions.

**Q:** Passage: The Bull and Terrier is an extinct type of dog that was the progenitor of the American Pit Bull Terrier, American Staffordshire Terrier, English Bull Terrier and the Staffordshire Bull Terrie

**Selected:** no

**Reasoning (excerpt):** The answer? What are all know this test.
4. What you don't know, so it's the answer: A good thing I'd like that in the first of the way is a question
- You are the question on? What do you are you need to be a bit of?
A great way to be a question
How can you can you? Can you could you’re a great for the test for the way to make a great idea of a bad breath.
1: Are you have you are trying to…

*reasoning_coherence: 0.40*

### Excerpt 2 ✗

**Q:** Passage: The immediate family is a defined group of relations, used in rules or laws to determine which members of a person's family are affected by those rules. It normally includes a person's parent

**Selected:** no

**Reasoning (excerpt):** 1. The other. If you a particular, and family of the first, a simple to a good, you will be the number of a "My brother who is not all those who will make it would be a lot of people, the same time, or a person, is a few people are usually be a couple of the people. In this is one another person, or his/her or other hand, the family, and your family, which can also known as "fifty, will have the…

*reasoning_coherence: 0.40*

### Excerpt 3 ✗

**Q:** Passage: The square metre (International spelling as used by the International Bureau of Weights and Measures) or square meter (American spelling) is the SI derived unit of area, with symbol m.
Questi

**Selected:** no

**Reasoning (excerpt):** 1. The problem.
I would call.
5. 14 days to the problem is an object and the following diagram is a table is a question or 0. I don't have to determine if my answer is 185. What is the first time to the way to the most important.
To calculate the second is the most of the numbers are given, not a problem by a very first thing to find that the answer. The same problem is a word
(5 - (if you have a…

*reasoning_coherence: 0.40*

---

## Commonsense Qa

*Why here:* Mid coherence; "your answer," "you should," "your subject," "the problem" appear on straightforward multiple-choice commonsense—the model talks to "you" and about the question even when the item is simple.

**Q:** Question: What is part of a republic like the USA?
Choices:
A. state
B. kingdom
C. democracy
D. dictatorship
Answer:

**Selected:** A

**Reasoning (excerpt):** What is in the answer this? Does the two reasons why did you ask your answer questions and answers are the question and how to the question
1.

*reasoning_coherence: 0.50*

### Excerpt 2 ✗

**Q:** Question: James slamed into someone playing football, and not for the first time.  He was concerned about the consequences of many what?
Choices:
A. exhilaration
B. interactions
C. head injuries
D. ha

**Selected:** A

**Reasoning (excerpt):** What is your answer to your child knows whether you do you have had enough information, 1. I would you think of the answer is not the same thing in the correct answers: Why do they need to ask for the other ways in the question, you should you are you are your answer questions.
This is the question is a little to read. I don't want to say, as the most likely you can do I don't understand the most…

*reasoning_coherence: 0.40*

### Excerpt 3 ✗

**Q:** Question: If you wanted to show off silk, what item could it be on?
Choices:
A. mulberry tree
B. garments
C. expensive clothing
D. parachutes
Answer:

**Selected:** A

**Reasoning (excerpt):** What is in the answer
2. To think about the question? Explain to be
t is not in the most people are the right, and your subject in the same thing?
a) Why was not an object, I feel, you have a lot of the problem is a particular, or what a man to be a lot of the other than 7 steps:
- What is. It’s why is not in your answer is not a way
It's a game that a car that an object. The way.
You know what…

*reasoning_coherence: 0.40*

---

## Hellaswag

*Why here:* High coherence (0.80–0.90). Continuation task; the architect excerpt has "your own experience," "the teacher and the course"—teaching/learning frame again. The makeup one stays on "your skin," "you will need"—consistent second-person, instructional tone.

**Q:** Personal Care and Style: How to vary your makeup look by season. Apply sunscreen before any makeup. The best canvas for makeup is healthy skin, and it's vital to keep skin healthy with spf. Before you

**Selected:** Allow it to absorb into your skin for three to five minutes before applying any of your makeup. To learn more about usin…

**Reasoning (excerpt):** 1. The answer this information for good job in the right hand, 1, and other people in the first thing to your skin and your muscles. Use a small area that you are in the most basic skills. This is your skin and the skin. In the skin. These are some tips on the way to take a great thing you can be more comfortable and they are not get to 3: you will need to your skin. For some of your skin will…

*reasoning_coherence: 0.80*

### Excerpt 2 ✗

**Q:** Having an ice cream: A man stands behind a food counter and places food in a cup with a stick. He then taunts the customer with the cup, keeping it out of reach. He

**Selected:** does this several times, hitting the guy with it every time.

**Reasoning (excerpt):** a lot of the problem
1. Once you need to do so quickly as a little different times of the problem in the problem. This is the question. A small. What is your answer.
6- It is a little fun with the same way to think of the problem is about the question.
This is it is a lot of the answer is not. But that you can you might think of the most of this, you can tell you want more or the problem when…

*reasoning_coherence: 0.80*

### Excerpt 3 ✗

**Q:** Travel: How to become an architect in canada. Study architecture at a college (or university) and obtain a bachelor's degree or master's degree. Education is an important factor for becoming an archit

**Selected:**  If you do not already have a bachelor's degree, you can find a colleges or universities near you by searching online. A…

**Reasoning (excerpt):** I have you are not. They must keep my first thing that can apply in the first three weeks of your own experience of the course, but it can work is a very important to work. In an online education. The course has not a college. The teacher and the course, so that a good work.

*reasoning_coherence: 0.90*

---

## Openbook Qa

*Why here:* Coherence 0.80–1.00; "you think about," "your answer," "help you," "your questions" throughout. The wrong saguaro answer has 1.00 coherence—again, smooth reasoning, wrong choice (many people vs. desert).

**Q:** If a UFO is flying overhead and looks small, then large, then

**Selected:** the UFO is approaching

**Reasoning (excerpt):** What is in the question about a little data as a big, then you think about a small part of a lot of the question, you have to make the answers on the problem?
4. How are not an example, it looks a problem. What is a person is a problem can you do you get the answers to determine the questions to answer to use the following question is a question the question. If there are some people and what the…

*reasoning_coherence: 0.80*

### Excerpt 2 ✗

**Q:** A saguaro has adaptations for an environment with

**Selected:** many people

**Reasoning (excerpt):** What is, you can tell them
you, we have to help you think about it is your answer: What do you are the information about what I just get in the same? And so. And if you can you know they're going to explain the information.
- What is right? Is this:
- How can you are all know how to see a better?
- What are so much time. How can do your answer is it is not as they have to look at all kinds of…

*reasoning_coherence: 1.00*

### Excerpt 3 ✗

**Q:** Water conservation could be a survival tactic in

**Selected:** New York City

**Reasoning (excerpt):** What is going to do they know?
One of the two ways to say the problem solving the best answer in the way. What are the issue is, let's right, and your essay is an issue, why it is to a great way, and the same thing to be a particular, what to have a little bit of the best of the question. They must be found in the fact that your questions.
A new study, and how to find what it. But now is it…

*reasoning_coherence: 0.80*

---

## Piqa

*Why here:* Physical/embodied reasoning; the model still uses "you," "your answer," "your brain," "you're going to," "I have a question," "how do you should I have"—mix of I and you, pedagogical tone. The Starbucks "short" answer (correct) has the same "problem / question / ask your answers" framing.

**Q:** Question: fingernail


**Selected:** can be broken on the edge of a bin

**Reasoning (excerpt):** What is
What are all questions: you? What is the other times you are some of thinking and answer is your answers to be surprised at least the wrong in the questions and then your answer? Does your argument. What do you do you have a question that I have a question in the most likely be about why you are you should know the correct answer questions is wrong? What are so that we will I will have…

*reasoning_coherence: 0.80*

### Excerpt 2 ✗

**Q:** Question: How can I pull/push my child in the swing while sitting down and resting?


**Selected:** Tie a string to the bar at the top of the swing, run the string to where you want to be seated and pull the string to mo…

**Reasoning (excerpt):** What is an example of the left with the car? I can also ask you are a table with your brain, or something that the back and you think that you're going to a small, it and then get to move your horse's a few minutes, and you are going to you are all you don't going to take a big difference between the same thing for you find the same reason to have some things. I am going to get to see where you…

*reasoning_coherence: 0.80*

### Excerpt 3 ✓

**Q:** Question: How can you get the smallest size drink at Starbuck's?


**Selected:** When ordering ask for a "short".  This is the smallest size they have.

**Reasoning (excerpt):** What is in the question?
1. Then be a book is how to do you will be an idea?
- The main idea is a lesson, it easier to understand the problem.
A lot.
The question?
- What does he can you have a problem is the answer is a particular question of how do you should I have a few tips on the question of? Does the answer to have to ask your answers: I am I have a question
A number of the word that a…

*reasoning_coherence: 0.80*

---
