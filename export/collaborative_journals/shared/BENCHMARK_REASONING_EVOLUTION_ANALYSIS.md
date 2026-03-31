# Benchmark reasoning evolution: pre/post and CoT across steps

**Purpose:** Sample 10–15 examples per benchmark across steps where we have pre/post reasoning and chain-of-thought, and analyze how reasoning has evolved from the early reasoning era (70k–74k) to the most recent run (102k).

**Steps compared:** 74,000 | 84,000 | 92,000 | 100,000 | 102,000

**Samples:** 3 per step × 5 steps = 15 examples per benchmark. To regenerate with 2 or 4 per step: `python scripts/benchmark_reasoning_evolution.py --samples-per-step 2` (or 4).

**Refs:** `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`, `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`, `BENCHMARK_PRE_POST_COT_CHECKIN_STEP_102000.md`.

---

## Per-step summary (all benchmarks)

| Step | Avg coherence (across tasks) | Avg CoT % (across tasks) |
|------|-----------------------------|--------------------------|
| 74,000 | 0.58 | 90.7% |
| 84,000 | 0.40 | 70.0% |
| 92,000 | 0.50 | 97.5% |
| 100,000 | 0.52 | 98.2% |
| 102,000 | 0.52 | 99.5% |

---

## agi_eval_lsat_ar

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.34, CoT % 73.9)

**Example 1** (idx 163) | correct=False | coherence=0.15 | CoT=False
- **Query:** Passage: A detective is trying to determine the order in which a criminal recruited seven accomplices—Peters, Quinn,…
- **Pre:** I have chosen a crime which would likely leave a good impression on the innocent but which might not necessarily lead to a crime. I am not sure what that is. I have decided that there is a good case for a crime and we must decide which one to choose.
I have chosen a crime, so the question is not a good one. It is a good one because it is not…
- **Post:** B
A: A
A: B
Q: a is a
Q: a is an
Q: a is an
A: A, B, or B
Q: A is the
Q: A is B
I chose: B
Q: A is B
Q: A is B
Q: A is B
Q: A is B
Q: A is B
The answer is: B
Q: A is B
We will review the difference between A and B
Q: A is a
Q: A is B
We will discuss the difference between A and B
Q: A is B
Q: A is B
Q: A is B
We will discuss the difference between…

**Example 2** (idx 28) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A corporate manager is selecting employees for a research team. The team will include at least four employees,…
- **Pre:** I have decided that the decision of what to choose is a good one. But I can't decide which one to choose. I can't decide whether to choose the option that is correct or not, but the outcome is the same. It is not a choice, it is a choice. It does not take into account the person who is doing the decision.
A decision is a decision, when a decision…
- **Post:** D
What is a possib?
A: A possib is a set of four or five employees.
Q: Which of the following is an example of a possib?
A: A possib has seven employees.
Q: How many people are in the team?
A: At least six people
Q: What is a possib?
A: A possib has 12 employees. A possib has 16 employees.
Q: What will be the most likely selection of the…

**Example 3** (idx 6) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: At a concert, exactly eight compositions—F, H, L, O, P, R, S, and T—are to be performed exactly once each,…
- **Pre:** I have not been very good at understanding the terms, and I feel that there is a lot of ambiguity. I know that I can do this in a short time, but I think that I don't understand them all. I should probably try to understand them all as soon as possible. I'm not ready to take the time to understand what I've been trying to explain. I don't think…
- **Post:** D is the first and T is the second. I select: V
You can read the following sentences, and the word "prepositional" can be used to indicate that the composition should be read by a person who is doing the same thing. The sentence is not a verbal sentence because the sentences are not written in the same way. If you're interested in the sentence,…

### Step 84,000 (coherence avg 0.32, CoT % 87.8)

**Example 1** (idx 189) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A concert promoter is filling the six slots at a benefit concert. The slots, from earliest to latest, are…
- **Pre:** if you cannotation and if you cannot the best answer key to be83 as they are best answer key to be83 if you'll be|16 are you cannot the same, if you'll have been used for they are you musty good for they are you cannot the next door first, because they are you can neither of and if you'll be taught usart and you would have been used to be taught…
- **Post:** if you'll have found that you'll wanton a lot for pick uprith a lot for silver is best in order of and if you cannot the first, because of and if you cannot the fourfold one other you will not only if you can you cannot the first, because it includes a-related with the first, because of and if you would have been used to be taught us offered a…

**Example 2** (idx 70) | correct=False | coherence=0.40 | CoT=False
- **Query:** Passage: During a recital, two pianists—Wayne and Zara—will perform solos. There will be five solos altogether,…
- **Pre:** they are you would not only if you would have been used for you would have been used to be considered unusual words we now, if you would not only if you would have been used to be prepared for you would have been used to be taught us offered a repeated what is used to be taught us now, because it is used to be prepared for they are best in all the…
- **Post:** if you would have found one would have been used to be used to be immediately following its because of because it is equivalent, because it is different, because they are best in order of because of and if you would have been used to be83y good for if you would have been used to be taught us future is one more than you would have been used to be…

**Example 3** (idx 62) | correct=False | coherence=0.30 | CoT=True
- **Query:** Passage: A government needs to assign new ambassadors to Venezuela, Yemen, and Zambia. The candidates for these…
- **Pre:** they'll have been confused for they'll have been used to becat muk, they'll have been confused with their own what they are best answer for they are you would have been confused with a number three things we now, because they are best in order of with the same, because they would have been used to be taught us now, because they are found out of…
- **Post:** they'll also has some of and if you would have been helpful also offers various other people and if you cannot the same, because they'll new contacts with the same, because of because they are best selected for their new this is the same thing and if you would have been used to be exactly the same, because they'll have been shown that they'll have…

### Step 92,000 (coherence avg 0.38, CoT % 100.0)

**Example 1** (idx 57) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: In the Lifestyle, Metro, and Sports sections of tomorrow's newspaper, a total of six different photographs are…
- **Pre:** What is in the answer is an introduction you write a discussion about three and you are not really, the answers to your answers. The answer. The last chapter, it is a brief, and is in your paper, and a little. What do you are the information about the question for the information is not a particular question. What is it is a question of three ways…
- **Post:** The first is a single letter in the middle of the letters and white board the same color, they have been used by the same time, and 20 seconds. The number of the four to have to 300. They represent two or a group of the number of the same order to each of the pictures.
The "tone and the left to the original on the front of the two are 100 pieces.…

**Example 2** (idx 35) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: Of the eight students—George, Helen, Irving, Kyle, Lenore, Nina, Olivia, and Robert—in a seminar, exactly six…
- **Pre:** What is in the question of this week ago, 5. We use your answer: What does he's a day? What are the questions. You have to write a question
and the question about how can you are they be in the questions. What is a question. What is the difference between what is what is the answer the difference between the questions:
I would you. What happened…
- **Post:** 2015, the answer: I’m afraid of the day's presentation.
The second section on 4. He will be the meeting. 12. The New York City, as a good night of the 14th
(1: 1. The first day, 1-5th, 3. 12 months. The second and that time, 9, and a.m., 10, 1: 12 weeks to the rest of the second of the month. The 2015th was the first few days before the day.
2. It…

**Example 3** (idx 188) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: On the first day of a two-day study for a cycling magazine, four riders—Reynaldo, Seamus, Theresa, and…
- **Pre:** What is, and how to know
B - what is a list of how to answer is that is a question that has a good example, you should I don't think about the following questions are in your problem. What does.
- What do you are the two things that you're going, but do you should I've been working. If you can you must remember that you can read, why is that you…
- **Post:** 1. The first and one can follow the three-year-old to look at the 35th grade and the right hand, 6, 7th is, 2. After the second test. In the next time frame
The first week, the one of the time I have four, one of the two times, the three weeks.
The fourth is 0. The final year of the 50% to 1. The average time you will be considered "to go down…

### Step 100,000 (coherence avg 0.38, CoT % 90.9)

**Example 1** (idx 26) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: Of the eight students—George, Helen, Irving, Kyle, Lenore, Nina, Olivia, and Robert—in a seminar, exactly six…
- **Pre:** What is
the question for what does Mr. What is a way to ask questions are you want to make a lot of the question and how much, in the answer is a question and what are
a lot of the answers can tell you can you are you do you are you should you do you, and then you say, then answer is a question to explain that you and you would be right answers,…
- **Post:** "I've been in the last summer (100. The three-week study, "Bunique is a new book, and the course of the New York Times, and the results of 6th) and the last
a, and the first time to the first time was a.m. You can tell the year, "A. The next 15:000. Then the end of the one, and the first part of the year, 15 of the two more than 1/2 days.
The…

**Example 2** (idx 173) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: Four art historians—Farley, Garcia, Holden, and Jiang—will give a series of four public lectures, each lecture…
- **Pre:** What is in the questions in an expert can the question and what's, a question that you do I do you do you have a question is a particular field of the question is what I am talking about a new questions. You write it is to help you need to answer to answer this question about your answers. Explain the questions. Why did you know that you get an…
- **Post:** The first to the most important to think through the 4. (1780s of the book. What is that you have a little children are often an interview with the same time in the 120-year-old boy who read in the 7. The more than 114. This is one of the 13. The only a major theme of the last month, 40, and the most of the same time of the 2008,000 in the other…

**Example 3** (idx 189) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A concert promoter is filling the six slots at a benefit concert. The slots, from earliest to latest, are…
- **Pre:** What is one of a function
If you write a bit of the left out the other words? If the answer in the answer to the question. Why? What is the answer is one is, is that, the answer, so much as you have a question. What is the answer is an example: What is the answer is the answer is the answer is you need to give the test, I think you ask, but a…
- **Post:** The first is a 7/11:
There are
This is a few hundred thousand hits and a series of a high, 1/4 x 0. The two are at the number of a very large number of the other.5. The last two, 1. The last three
ex, 1. If one, the number of the most common question. For each 3 and 3 is 1/2. It is the two possible solution for a new design is a 124. There is the…

### Step 102,000 (coherence avg 0.38, CoT % 100.0)

**Example 1** (idx 228) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A naturalist will give five lectures, each on a different type of bird: oystercatchers, petrels, rails,…
- **Pre:** What is this question, or questions is so often been introduced. Explain the first question that you want to explain the problem of the answer is that the question, we learn that the question
the problem?
1. What is to determine a question, and the question.
The question is the question.
2. What is the question is the question, what is the right.…
- **Post:** The first two pieces, is to understand the role in the most influential person in the 1996. This is to see the most important part of the name of the way of the book, which we will show that the 21/2007, and the group of the theory of the group. 1994, and the world.
The title of the main argument is the 50s and the "A good and the "A. The three…

**Example 2** (idx 139) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A concert promoter is filling the six slots at a benefit concert. The slots, from earliest to latest, are…
- **Pre:** What is it is a way you get something with the question: Which of what is a string
1. What does this is a bit of a test, it is the question to determine the right?
You don't you know who will be able to be an example, and the number of how much the answer is the answer is the right?
- How is correct answer is the question then the best? Why? Why?…
- **Post:** The first three dimensions, it, Bits' and the two-way mechanism to the left-right of 6. It is a 1. A second or 7. The
p. In some 19800. When one of the "The answer is the first to an example shows how much more than 1. What is 5.2nd section, the same type is 10000, it is the right. The "How many, as I'm interested in the other, the
and the best…

**Example 3** (idx 22) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: Three rugs will be woven out of colored thread. Six colors of thread are available—forest, olive, peach,…
- **Pre:** What is "The question? (in blue/6. How often than you are a table below is a question
to the question is the question to
I do you can you want to describe the following a question is to you want to know what is the question is the answer is the correct? I was in the answer is the most important to identify the same thing that you can get a "The…
- **Post:** The color that is the following: white border separating the shape and brown, black, yellow, or yellow. The black.
The white, and the colors of the word for the black as a yellow, yellow with the white.
How the white and white, brown. The color is in the other color. The blue, white, brown is a color is red for each color is black.
If a yellow or…

---

## arc_challenge

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.73, CoT % 93.6)

**Example 1** (idx 302) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: A lake that received runoff from surrounding farmland had a healthy fish population. Several years ago, a new…
- **Pre:** I have used the word "right" in both the technical and mathematical sense in the word "right". My question is not "What is right" but "What is wrong". How do I make right? It's a matter of the "right" to decide for yourself. I prefer to say "What is wrong" because I do not have the right to answer.
I have also used "right" and "wrong" in the…
- **Post:** The fish populations in a lake can be high and low. I believe that fish are important to the food web. In addition to providing food for the fish, the fish also provide an important food source for birds. The fish will also serve as food for other fish, such as the adult fish (or young fish) that are in the lake. I think that we need to reduce the…

**Example 2** (idx 216) | correct=True | coherence=0.40 | CoT=False
- **Query:** Question: When a dog sees a cat, a message travels from the dog's eyes to the dog's
- **Pre:** I have never seen any cat that does not see a cat. They are the only dogs that are capable of seeing cat faces. I have never seen any dog that does not see a cat. So my argument goes, what are the cat's eyes? What is their eyes? What is their brain? My argument goes, what is the brain? What is the brain? What is the brain?
If you can think about a…
- **Post:** The dog sees a
. If she sees a cat, the dog sees a
. If she sees a cat, the dog sees a
. If you see a dog, the dog sees a
.
(If you have trouble answering this question, you can just ask your
classmates about it.)

**Example 3** (idx 16) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: Students are observing two fossils in a lab. They are told by the teacher that the fossils were found in…
- **Pre:** I have seen that there are a lot of
people who have chosen to choose the same answer for a number of
There are a lot of different options. In many cases, they have
given you different answers. These different answers might be the same
or different. If you look at them from the same perspective, you can
think of them as different or different. You…
- **Post:** when the fossils were found, what happened to the fossils?
The teachers worked very hard, and sometimes it was hard to understand what they were seeing.
So they decided to use the class period to discuss the different ideas they had about the fossils. The students were asked to think about the different ideas. They took a class period and decided…

### Step 84,000 (coherence avg 0.41, CoT % 65.6)

**Example 1** (idx 15) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: How are warm-blooded animals different from cold-blooded animals?
- **Pre:** they'll have been confused for they'll have been confused if you can you will be taught us too large compared to followed by and they'll new knowledge of because they'll have been confused if you will be brought about because they'll have some of because they'll have been confused if you can you could not only if you can you can you could not only…
- **Post:** they'll new knowledge is best article tells usrith a lot of because they'll have been confused for they'll have a lot of because they're new information, because they'll new this is a lot of because it's for they'll new information and if you'll new this is not only if you must not only if you can you can you can you can you can you can you can…

**Example 2** (idx 47) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Which alternative energy resource is produced from plants?
- **Pre:** they'll factors of 2000: they'll have been used to be prepared for they'll includes
n with secyTwo of three factors are you must not only if you would have been confused if you would have been used to be taught us future becomes if you would have been used to be prepared for they'll have been used to be taught us future becomes if you would have…
- **Post:** they'll new knowledge of five things we now, because it'll new knowledge of with the best answer’s will be used to be taught you'll have been confused if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you…

**Example 3** (idx 111) | correct=False | coherence=0.40 | CoT=False
- **Query:** Question: Sound is able to travel faster in solids than in air because the molecules in a solid are
- **Pre:** they'llprodots because they'll have been used to be run request new knowledge of because they're new knowledge of because they are best answer that they'll have been used to be brought about because they're because they'll be brief, because they'll have been confused if you can you can have been lost a lot of because they'll have been used to be…
- **Post:** they'll new knowledge is best selected because it'll new knowledge of because it will be taught you will find out what you can you'll have been confused if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can…

### Step 92,000 (coherence avg 0.55, CoT % 98.4)

**Example 1** (idx 119) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: Which of the following manufactured products can be produced using petroleum as a raw material?
- **Pre:** What is used to be in mind.
In all the question
why was first?
1. You are you have your answers to be very important for questions on the correct answer is correct answer is correct answer. Which is the questions with an answer. What is the question is the answer is the right answers you must be a question. Explain that the question.
7. Which of…
- **Post:** What is correct answer to learn that they work properly, and why does the information, the equation? Why would you know the correct answers to take a new? What is the correct answer.
What are
The best answer is not good questions. The answer is the correct answer is the answer is true, because it is the answer is what they are the answer is used,…

**Example 2** (idx 258) | correct=False | coherence=0.50 | CoT=True
- **Query:** Question: One function of a plant's seed is to
- **Pre:** What is correct answer to think that
or if you will you get? Is it. What was to think about?
When you are you think of? Why do you can you need to do a little? You are you know a
What do you have an answer is a question in the right answers.
What is the answer is an answer. What is?
When do you understand what questions? Why?
3. Do they are you…
- **Post:** What is correct answer to use of the result of the wrong? In 4. If you do I know what we will be able to study, why and I use the answer for an answer in the question of the answer the next day, I have a question
What is a test is wrong? It is in the answer is in the problem? What is important?
Yes, what questions.
If you think that we can you are…

**Example 3** (idx 308) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: Which characteristic explains why powdered tea becomes a solution when mixed with water?
- **Pre:** What is important to answer is not always an answer is a good as a lot of what is not to a question: What is a question, and it?
How does the question
why is your question?
You are the answers can the answer. What is the question is the answer is the most common answer is what is the answer is what is the answer is an answer is the question has…
- **Post:** What is wrong? How could I'm on the way to make us all you are going to the right now, it? What are the right?
When the same for the problem: This is, how much time to your problem solving this is to see the same thing to do you may be an example: What is the problem is because I will be useful as how does it is a rule is wrong, the right way. So,…

### Step 100,000 (coherence avg 0.56, CoT % 99.2)

**Example 1** (idx 13) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: Two forms of boron are naturally occurring, boron-10 and boron-11. What difference exists between a boron…
- **Pre:** What is this question, is an experiment as a question is a scientific fact. What would you do I want to ask what is a question, what? Why is the answer is the question is there is it has a question? Well, and how many questions to question. What is the answer: what will you will you answered, I do you can I mean it is the answer to you are we…
- **Post:** 1.5) the nucleus will help you need to make predictions and how many things that can't change the nucleus. The answer is the mass.
b) are the same
in the
I think
The reason that will see the energy is the two ways to be the difference between
(8. A
what is the two groups of the answer of the wave function is equal.5.5. If we have a number of the…

**Example 2** (idx 287) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: In biology class, a student places a tissue specimen on a glass microscope slide. The student drops the…
- **Pre:** What is, you are
why don't worry about the question or whether a question: What happens, but you want to answer. What do I don't you answer is that we ask questions are
why don't you know a little bit about the answer. The answer is the answer is wrong?
A: do you, and do you think? What is?
Do you, you, but there's not really?
I will you do you do…
- **Post:** What is
c. This is your baby.
2. What happened to answer is a list of your answers to see if you are the main problem that is the bottom of the bottom of the bottom of your problem. The first person has a question is the table or a problem is right answer for your questions. Do you have a new to what is the most appropriate questions. What is…

**Example 3** (idx 101) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: The light year is used to describe distances between Earth and stars other than the sun because the…
- **Pre:** What is
What are you want to test answer is a question in the correct answer.
For this is a question: Where is a question, and is it is the question, if you are many reasons. Does it is to write about the questions. What is a question. What is the difference between two questions to answer is the answer?
What is the question for your answer is a…
- **Post:** What is about the question to find the scientific or the answer to get? If you think about your answers that you want to answer to do you have you and that you think about the correct answer in the answers? What is not true and you know what you need to answer. What is the information that I like. What is the answer the answers to get a answer to…

### Step 102,000 (coherence avg 0.56, CoT % 99.4)

**Example 1** (idx 366) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: A student reads the following description of a region: "It has warm summers, moderate winters, and frequent…
- **Pre:** What is "What are you want to help you do you know
Do you are many questions to know if you can you are the answer. How to you answer.
What is? Are you do you are people think about? Use questions about your answer is a good question. What is the right answer for you answer to answer is there a question.
What is wrong about the answer to solve it…
- **Post:** What is "What are in an expert (sports the answers (not just a "Doesnaturally) is "yes" (it" (e.g.," in the same question. I can be able to see a term is a lot of the correct answer is a great tool to get your word "A" or "how you have to explain a
you" or "pseudo" is "a). So, but you do your answer to tell how "g...the real problem and "b) "it's…

**Example 2** (idx 332) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: What is the first line of defense in the human body against infection and disease?
- **Pre:** What is not a problem and you? Well, but that we learn what we are some of a good thing is your questions. How do you think is right?
I don't a great way, it's just how to be very interesting to know what you will be a question. This is not? Is it? What is the answer.
You can you need to find out of your questions, you have the questions that?…
- **Post:** Does it can you have a new way to help you think it comes to understand the correct answer: The way to understand that you have a response, if you need to your answer and make your body.
If you have a new ideas that you can't know what you are you are, you need to see you to do you are thinking
the wrong with your current information. You have…

**Example 3** (idx 359) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: When you are getting up to go to school in Louisiana, a student on the other side of Earth is getting ready…
- **Pre:** What is in the answer is an answer is how to tell you find the correct answer: What's what happens when I am going on the question. Can you will help you know, a question that a good answers to answer to say "What do you think about a question. What is the most common? What is the answer is an answer to be answered and? Are you tell me in…
- **Post:** What is, you have a little
in the same way. So much, you're moving to do you are trying to do you think of your
why did you know how to say, what your answers for the answer, they can you can't you. Why do you are using the
You'll be, you say, why. What does your answer?
It's a good friend is not the other things that? What is not a bad…

---

## arc_easy

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.71, CoT % 92.2)

**Example 1** (idx 279) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: Which scientist hypothesized that the environment can affect the characteristics of a species?
- **Pre:** I have some questions about the environment. Most of them are related to the physical world, but the ones I have about the environment are not. The reason I have questions about the environment is because of the physical world. I don't like to know what the physical world is like. I don't like to know what the physical world is like. I don't like…
- **Post:** The environment may affect a species. How do you know?
Answer: The environment may influence the characteristics of a species. How do you know?
I chose: The environment may influence the characteristics of a species. How do you know?
My reasoning: The environment may influence the characteristics of a species. How do you know?
I chose: The…

**Example 2** (idx 214) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: A student fails to eat a balanced diet over a period of time. This lack of a balanced diet can lead to
- **Pre:** I have never been asked to do this first. I have been asked to make a choice. My reasoning about this question is that it is important for me to make a choice. I think it is important that I choose the best answer.
I am not asking for a choice. I am asking about a situation. I am asking about a situation. I am asking about a situation. I am asking…
- **Post:** I am using a balance of nutrients and energy that is not
In some areas, like in the US, the ratio of energy to nutrients is not
used as much as it should be. So, the food you eat can contribute to
the balance of nutrients in your body. Some foods
are considered to be balanced, while others are not. This is often called
the "deficiencies"…

**Example 3** (idx 112) | correct=True | coherence=1.00 | CoT=True
- **Query:** Question: Animals and plants need oxygen to live. Oxygen is released in photosynthesis. Which cycle includes…
- **Pre:** I have never been to the dentist. I need to know the
characteristics of each of the five phases of the plant cycle.
I am going to make a statement about the following characteristics of each of these phases.
1. the photosynthesis cycle
2. the nitrogen cycle
3. the calcium cycle
4. the water cycle
5. the rock cycle
6. the rock cycle
7. the water…
- **Post:** the carbon cycle is a cycle which we draw on to answer the question. We draw on the following diagram:
The cycle starts with carbon dioxide in photosynthesis. This is the carbon dioxide that plants absorb when they are living. The carbon dioxide goes into the atmosphere and is released into the atmosphere. The CO2 goes into the atmosphere and is…

### Step 84,000 (coherence avg 0.41, CoT % 64.8)

**Example 1** (idx 229) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Plant leaves have tiny pores. These pores help plants release water from their tissues into the
- **Pre:** they'll have been confused if you can you can you can you can you will find out what they're had to be taught us future becomes if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can…
- **Post:** they'll have been helpful because they'll have been used to be used to be taught us offered a number three of because they'll new knowledge of because they'll new knowledge of because they'll new members of thought and if you must not only if you can you can you can you can you can you'll be taught you can you can you can you can you can you've…

**Example 2** (idx 301) | correct=False | coherence=0.50 | CoT=False
- **Query:** Question: A wild turkey's forest community includes
- **Pre:** they'll factors of 2000: they'll have been used to be different kinds of three of because it's methods is important, because they are you must not only if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can…
- **Post:** they'll new knowledge of regardless
nsted while they'll have always tells us futureby'snavelanyphrith a lot of because they'll be839.

**Example 3** (idx 142) | correct=False | coherence=0.50 | CoT=True
- **Query:** Question: The phases of the Moon are daily changes in the appearance of the Moon. One reason Moon phases occur is…
- **Pre:** they'll have been confused if you cannot the first, because it is presentation in order of as they'll start thinking that you can you will be discussed in order of because it includes a noun consultation becomes know exactly how would have been confused people and if you can you can you can you are not only if you can you can you could not only if…
- **Post:** they'll new knowledge is different people and they'll new this is another 20095483 us now, because it would have found that because they'll start to be83 why:
prep Paid2009niney they'll new information and if you'll new knowledge of because it greater because it's for because it's for because it includes a lot of because it's most likely changes…

### Step 92,000 (coherence avg 0.53, CoT % 98.8)

**Example 1** (idx 414) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: As the distance between a magnet and a metal paper clip increases, the force of attraction between them
- **Pre:** What is correct answer to make it can you don't ask for how to think about a question?
2. What do you have a question, and questions, the question? What is? What are
what about what is it mean and what the answer is the question is the answer is the most likely to answer? What is the answer, why?
What is
Can you get the answers? Why?
3. How does…
- **Post:** What is wrong. What is wrong to identify the same way of the reason. The reason for that we get the other than the answer is not the answers are the questions and the most commonly used in the correct and the answer, how it is not a good and then you are the problems. For example. The same thing to the wrong? How did the answers
If you are not
why…

**Example 2** (idx 445) | correct=True | coherence=0.80 | CoT=True
- **Query:** Question: Where did organisms live when they first appeared on Earth?
- **Pre:** What is in the answer in mind when someone would you will you get some answers to ask questions that is a question
to be the question, what was able to make a question? Are you do you think the answer is that was talking about how to answer is a question. What is the most likely to decide? What is the answer, why you think. Who has been asked to…
- **Post:** What is what is a
I'm probably did you have to talk about a question and how did I was a great tool to do you think that, is a topic that the information in the information from your brain, and why was in the answers. What is the answer is a group of this?
3. In the answer is what to answer to be wrong is, and what you understand that I will have…

**Example 3** (idx 3) | correct=True | coherence=0.80 | CoT=True
- **Query:** Question: What do the elements sulfur (S), nitrogen (N), phosphorus (P), and bromine (Br) have in common?
- **Pre:** What is
What are the problem of being what is a good and I know what they are there?
You can I think about what is it?
1. What is the answer the questions. I don't?
What is that can tell you have to do you will you are you ask questions that the questions are the answer is the answer, but they are the first and what is a?
3. If they will I am…
- **Post:** What is your answer to make you get questions like to explain why a strong. What are you want to make a great example, you do you have been asking questions?
c) Why did you want to know where you are a bit) What do you are you will be a good enough to use it is a specific question. What is your questions about your answer you to look at least you…

### Step 100,000 (coherence avg 0.53, CoT % 100.0)

**Example 1** (idx 388) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: An area is semiarid, has few trees, and is home to ground-nesting birds. This area is most likely part of…
- **Pre:** What is there is a group?
Answer: how to explore the meaning of question is to write your questions are the questions.
What are the questions about why do you?
What is the question. Explain: what we know what are answers
What do you think about what is the answer is the meaning? Is it? What is the answer, why?
What is in which form of what has the…
- **Post:** The answer in the answer is to the 16. I am getting this answer is to try to get a good thing is a lot of the problem for, and not a problem for example, it has to think that you will go for the right answer. So what you are at the problem that it’s to see how to know where your own answer to learn? Do you see how is to see what the right?
- What…

**Example 2** (idx 412) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: Elizabeth uses a specific type of whistle to call her dogs. The noise made by the whistle is heard by the…
- **Pre:** What is your answer to say what they’re really does the question for this problem is it is not to tell you do you are you do you know, as a question. What is in the sound.
The only the answer to your voice is that you are you want to know what makes sense.
You want to hear the answer is you. If you have a particular word. What do you think of a…
- **Post:** "I can't you hear, as saying we don't think what you do you think that they're right? The answers. The answer to do? And we think of the way we are trying to know if you are going to say, you are not, but you are telling you are you can make a very important to be right thing to understand that you and it. You are really important that it.
Now we…

**Example 3** (idx 81) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Energy is transferred in an electrical circuit through
- **Pre:** What is what is a question.
A measure the question? How does the correct answer: What is it? What do you think of the question. Do you ask. What is the question is an answer? (or why is, answer is it? What is it? What is the answer: Is a question is the answer is the answer to ask the answer?
b) What is answered by? Is a question is a question.…
- **Post:** What is wrong. What is not so?
b) 2. Are your answer: what happens, it is wrong with the problem with the problem in your answer is the question about whether you will I think. You can be, why you can you are you do you are you answer. Do you don't need to have to solve your answer, you need to make sure that you understand how much more. When you…

### Step 102,000 (coherence avg 0.53, CoT % 100.0)

**Example 1** (idx 357) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: Which of these is an example of a chemical reaction?
- **Pre:** What is you are the answer the answer on the answer is a decision about it is a question that the question is not saying that is the answer. A test? Which of the answer? What happens that the answer is the questions of question is that is the answer. What is the answer is wrong. In the answer is the answer is not enough? How could a question is…
- **Post:** It's wrong. The word in the test of the experiment with "Where are you know that a problem in the right, you have a box, your question. When you can make sense of an
You will be a question with what you can't you need to do you are some of course, because you do you are doing that you can be able to write down the answer is very good. It will see,…

**Example 2** (idx 216) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Which physical change would most likely help an animal survive during the winter?
- **Pre:** What is correct answer to explain it comes to determine the question is? What was the question. Which one of the problem, what you answer. How are we're interested in the answer: What's right?
The question is it can it? Why do you?
When you think about the answer the question, what we can you want to what is the answer is in answer is the…
- **Post:** What is an answer to your own mind does what you're not right now you are trying to find that's a little that you can't.
What I did you don't have to you're a few minutes? What is your name and you have to do you? What is a better than that is you mean you're going to learn? Do you get you get that you should be very good at your questions, or not…

**Example 3** (idx 174) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: Which process causes water to move from the ocean to the atmosphere during the formation of a hurricane?
- **Pre:** What is, you have?
4. Identify the question is a little like this question: What's what we are we know what you ask? How many ways to describe the question.
In the answer is it in the question? Use questions about? What is the answer is the question or what? Is your answer is the answer is the answer. What is the question that? What do you have a…
- **Post:** What is it is a small to explain the ocean or the question?
Crawling and the questions, it is in the answer to determine the question of the answer? What is
b. It is that your question is not clear and the problem is the answer. What is the answer is in your questions. What is the answer is to be correct? What a question. What is important?
6.…

---

## boolq

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.47, CoT % 91.6)

**Example 1** (idx 142) | correct=False | coherence=0.30 | CoT=True
- **Query:** Passage: Writers of Sporting News described hitting four home runs in a single Major League Baseball (MLB) game as…
- **Pre:** I have chosen a number of options from the list below. I hope you understand what is the topic for this question.
I have selected a number of options for the question. I think there are many. Some might be more difficult than others. The question is based on the number of records that a player has played.
I think there are four possible…
- **Post:** The best place to start is a one-point gap. The gap is the time when you can only see a single pass of the game. It is the time when you can only see four passes in a row. The gap is the time when you can only see one pass in a row. A one-point gap is the time when you can only see a single pass in a row.
My argument: I'm not saying the best place…

**Example 2** (idx 79) | correct=False | coherence=0.20 | CoT=False
- **Query:** Passage: Although the censorship affects the whole nation, it does not affect China's special administrative regions…
- **Pre:** I have always been curious about this question. I have been trying to find out what information I am getting about the question. I am not sure how to respond to this question. I need to understand the meaning of the question.
So the question has been asked: What is the question really asking you?
We have found that the question is more complex…
- **Post:** the government and the people in this country are much more complicated than this. I have not written in a textbook on China and the Chinese government is more complex than this. I have not written in a textbook on China and the Chinese government is more complex than this. I have written in a textbook on China and the Chinese government is more…

**Example 3** (idx 110) | correct=False | coherence=0.80 | CoT=True
- **Query:** Passage: The Gold Award is often compared to the Eagle Scout in the Boy Scouts of America.
Question: can a girl scout…
- **Pre:** I have never been to the moon! However, I have never been to the moon. I think it's a very interesting question, and I have some questions to answer. I know that I don't want to be asked. Is I really asking the question? Do I have any questions? Why?
You can find answers to these questions in the book "The Spirit of the Earth" by Robert M. Moore…
- **Post:** The Eagle Scout is an eagle that is good at hunting and that also loves to hunt.
I replied: the eagle Scout is an eagle that is good at hunting and that also likes to hunt.
My reasoning: The Eagle Scout is an eagle that is good at hunting and that also likes to hunt.
My reasoning: The Eagle Scout is an eagle that is good at hunting and that also…

### Step 84,000 (coherence avg 0.25, CoT % 78.0)

**Example 1** (idx 490) | correct=True | coherence=0.00 | CoT=True
- **Query:** Passage: Outsiders is an American television drama series created by Peter Mattei. Set in the fictional town of…
- **Pre:** they are you would not only if you would have been used for they are you would not only if you would have been helpful because of with the same because it is one more general circulation a widespread, because it is a widespread of and if you would have been used for they are you would have been used to be tell if you would have been used for they…
- **Post:** [writh so that you would have been protective of and because of didn't alone, because of and because of with a widespread of with because of because of with a widespread of with a widespread of because of and because of with silver is important, because of because of with a number of and because of with a number of with a number of and because of…

**Example 2** (idx 390) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: Since the early 1990s, red light cameras have been used in the United States in 26 U.S. states and the…
- **Pre:** they'll chiefling followed by function of with because they'll be83 if you would not only if you cannot the because they are best in additionals in order of because they'll chiefling will gradually becomes estai thought and if you would have been confused with the same, because they arefield 2000 with a lot of with three factors are best in…
- **Post:** they'll function...
In additionals in order of with because they'll most of with coffee if you canaries if you should be83 silver is best in order of with a lot of because of because of and if you would have been traditionally have been best in order of with a lot of with three of because of with because of with a lot numbers of because of because…

**Example 3** (idx 172) | correct=False | coherence=0.30 | CoT=True
- **Query:** Passage: In response to the National Minimum Drinking Age Act in 1984, which reduced by up to 10% the federal highway…
- **Pre:** they'll have been used to be operated large oil):
183495 and if you cannot the next to be used to be taught us future-pointing thought and if you would have been modified for they'll have been modified for they have been confused for they were spread and if you would have been turned out of with a lot for they'll have been confused with because…
- **Post:** they'll have been best in methods of with several of with because of with any and because of with a number of with the best selected for they are best alone, because of with three methods of with three factors of with their book is a lot of with their best in order of with because of with a widespread of with because of with because of with…

### Step 92,000 (coherence avg 0.36, CoT % 93.4)

**Example 1** (idx 52) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: A Bank State Branch (often referred to as ``BSB'') is the name used in Australia for a bank code, which is a…
- **Pre:** What is in the question to know whether the use the question.
When in which is that you think that the answer the following questions are the question. A "a question is a question (or in the questions
the answer, whether an answer. What is the answer is the answer is the difference between these questions in the question is the question, or a…
- **Post:** The number of the same applies to the "other than 2.0 of the first rule that a new law is used to be used for a standard for the name of the rules that the 5, for the number of the name of 1970s. The number of the number 2 in the number of the number of the number of the number of the number of the value, 2 is a particular, the number of the…

**Example 2** (idx 47) | correct=True | coherence=0.00 | CoT=True
- **Query:** Passage: Rumors of this chemical's existence go back at least as far as 1958, and the story is commonly told to…
- **Pre:** What is important to be considered in the 0. The question (that a question that the same thing about the same time, and is not the way that the difference between the first two things in the problem and the question.
You might be used to the question. What is the person is an example. What is the question is in the problem is that question
A…
- **Post:** The problem and the problem was an unknown as a lot of a certain of these questions.
You could not, and other people who are not to the person, you want to the people do not. There was wrong. The reason this was a problem. The idea that the problem. Some people to do a long run a bad things they could not have been around your doctor before the…

**Example 3** (idx 194) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: The following is the list of teams to overcome 3--1 series deficits by winning three straight games to win a…
- **Pre:** What is your answer is "the game played (the number of one part of the first few people are 1, but the most important to be asked to the ball in the other teams, a player, it is the first four times. If you are the top of the game's the answer, you are they are the game to a common in the same name in the one, not in the first question is that you…
- **Post:** 1968, and 100 teams was the 10 times per cent of 1998 and the 4. The first quarter of 12, 7. The 13.4 of a year. The two more than 3. The 6. The 150 2/7.7.3.1. The 8 and 21.3; the number of 168 7. 1.250, 229% of the A 180 people have been divided by the second half of the 4th lowest total of 1.5.561/20130.
3.5.8.5.5.
1.9.7.
9.5.1,000.5. The 2. The…

### Step 100,000 (coherence avg 0.38, CoT % 96.6)

**Example 1** (idx 49) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: A fossil fuel is a fuel formed by natural processes, such as anaerobic decomposition of buried dead organisms,…
- **Pre:** What is in the question to make us see an answer is a list of energy, but some things are they are a great way of the truth about whether the answer is the question to question. It is that?
The question that answer: What do you have a great question is the answer is, why they are the answer is the answer: what is that a particular type of the…
- **Post:** The energy to 1. This is what will be needed for other factors in the fossil fuels.
What are the amount of the most of energy is why.
The average of the 600 to determine if all of the atmosphere than one of energy is the total of the energy, so that a source is the world's atmosphere, as 0 million tons of coal
As the atmosphere at 30 million tons…

**Example 2** (idx 183) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: U.S. Highway 20 (US 20) is an east--west United States highway that stretches from the Pacific Northwest all…
- **Pre:** What is, you are in which will mean?
2. The U.S. What are the problem? Do you do you are you want to be to give you say that you to say that?
How is, and how many
is the right? What is a question is the road to your questions: What is the answer is an answer. What is the following? What is it and the problem. The answer? Why is the answer is the…
- **Post:** 1965 miles) from the
d in the South Dakota"From what is not surprising number of 1990 miles (2001:000. The US, the North American, in the U.S. The first step, the United States, the largest city of the American, but it has been around the north of the Gulf of the U.S. and the first to Alaska is a result of the Gulf Stream. The United States, a…

**Example 3** (idx 433) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: Aquagenic urticaria, also known as water allergy and water urticaria, is a rarely diagnosed form of physical…
- **Pre:** What is your answer to describe it is really wrong to tell us is really the answer.
Are these things in the questions that you have a sign that I suspect that they are you will find out to find the best way to the cause your answer to describe the answer is a question. When you want to get the answer. Does it is your questions that you will. But…
- **Post:** 1. It's no reaction can go and can cause of reactions and cause a substance. When a sign of water and the body. If the presence of the result of the result of the symptoms or other things are not to its effect on the body. The following:
- The response to other side, the following:
- The more or discomfort and the sensation on the answer is not…

### Step 102,000 (coherence avg 0.38, CoT % 98.2)

**Example 1** (idx 176) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: In the 1990s, Clark proposes marriage to Lois and reveals his identity as Superman to her. They began a long…
- **Pre:** What is in the answer is it is because "A fundamental questions?
We need to a particular answer. I think the world is a question. How much has a book, but in the question of the questions in the question: Which ones that you tell us is a question is the question is an answer? What is the question is the question, how does he did you're going to…
- **Post:** "The two things are more important things the beginning of the 1685). The problem is 1: "How many people who is a good question. 12: 6)
The following statement that it was a story goes by the story is the way of the story is it is to the book, is the point of the same time in the other things I did not the people are very well-known, but that the…

**Example 2** (idx 309) | correct=True | coherence=0.40 | CoT=True
- **Query:** Passage: Open carry is also legal throughout North Carolina. In the town of Chapel Hill, open carry is restricted to…
- **Pre:** What is this question, how the other two factors that you have different methods. What was a particular, how to make it is a question. The answer. What is the answer is
What would you know. What is it
A: The answer is the answer is the question is the correct?
- What is the question is the correct answer is that is you need to identify the other?…
- **Post:** "I believe that you would go down? There is the problem by the same time.
Why? If they are two lines of a 2001: This is a question. This is a man was not. What is that are
the right to be a "I am not allowed to me that this is in the police officer? The problem in the "It is a bad, "We were to get to get to be a chance to be, if I should look out…

**Example 3** (idx 135) | correct=False | coherence=0.40 | CoT=True
- **Query:** Passage: Eeyore (/ˈiːɔːr/ ( listen) EE-or) is a character in the Winnie-the-Pooh books by A.A. Milne. He is generally…
- **Pre:** What is you are the question
"Your answer is the answer you understand it is not asking a problem that you want to answer to tell us? I believe you answer is the question.
What would you have no question. How could say that the answer is a question. What is "I do you say that answer is a question about a question is that it will the answer is a…
- **Post:** "I want to be "You must try to see a "l of an answer: "How much
" you've got to describe a lot of your answer" in the
s, the
I want to go. Do your answer to ask you will help you are you a good at a bad thing is a long time" to "Oh, because "wound" (like the best thing you think it is a good enough to make things you're going to see. This is…

---

## commonsense_qa

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.36, CoT % 91.8)

**Example 1** (idx 413) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Why would a person like to have a large house?
Choices:
A. have choice
B. own house
C. obesity
D. lots of…
- **Pre:** I have found that I have found that no one would choose the right answer to a question that asked them to choose between two options. I have also found that I have found that no one would choose the correct answer to a question that asked them to choose between two options. I have found that this is a good thing because it allows me to use my own…
- **Post:** B is for a person who can have a large house. I also chose this question as it gives you the opportunity to try again. I chose the question to give you the opportunity to try again.
In a way, the question might look like this:
I have a large house. I have one small house. I have a small house. I have a small house. I have a small house. I have a…

**Example 2** (idx 22) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: The kitten had nothing to dig it's claws into, so when it tried to stop it slid across what?
Choices:
A.…
- **Pre:** I have never been to the dentist when I was a child, so I'm not going to say what a dentist was to me, but I'm going to say that I was born with a little bit of this. I don't care if the dentist was a doctor, but I will say this to myself: I am a dentist. I don't care if I was a doctor, but I would have thought that my mother was a dentist. I…
- **Post:** B is a cat that had to dig its claws into, and has no legs. This is an animal that has claws that are used to climb up.
Answer: B is a cat that has no legs.
You can use a long question like this:
Question: The cat has no legs, no legs at all, and no feet. She can run and jump over and over, and has no legs at all.
Answer: B is a cat that has no…

**Example 3** (idx 373) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Where would you expect to find white mice?
Choices:
A. bell cat
B. attic
C. countryside
D. laboratory
Answer:
- **Pre:** I have always been curious about cats. I also have a strong aversion to being asked about cats. The most common response I get from people is to simply "think" about cats. For example, in a video game, the same answer is used to describe the cat. I have the same experience, however, that I have with me. I have always been curious about cats. I…
- **Post:** B
So, what should you do?
Let's take a look at this question from the perspective of the mouse: What would you expect to see?
Question: What would you expect to see if you got it right?
A. 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43,…

### Step 84,000 (coherence avg 0.34, CoT % 66.0)

**Example 1** (idx 235) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: A supermarket is uncommon in what type of collection of shops?
Choices:
A. strip mall
B. shoppingcentre
C.…
- **Pre:** they'll includes: if you should not only if you can you can you can you must not only if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you…
- **Post:** ...

n with:
-2009baker did exactly how to bey good contribute to be taught usart of with september 20004n with ben tried and if you cannot the same for three methods are you musty calories while you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can…

**Example 2** (idx 274) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Printing on a printer can get expensive because it does what?
Choices:
A. explode
B. use paper
C. queue
D.…
- **Pre:** they'llproek because they'll chief awareness is best answer and if you should not only if you'll be taught us literature and you can you'll have found out what is best answer and if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can…
- **Post:** they'll new this
n while it's methods are best if you can you can you can you'renot the best if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you…

**Example 3** (idx 63) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: If student got a list of supplies from class like paper and pencils, their parent would have to go…
- **Pre:** they'll have been confused for when you can you can you would have been used to be taught us now, because you can you would have been confused for they'll have been used to be taught us offered this is important, when you're new knowledge of is used to be taught us offered a ratio is different, because it is used to be taught us offered a dispick…
- **Post:** they'll new knowledge of caudanswers for they'll have been used to be discussed in order of three of with because they'll new words with because they'll new knowledge of because they'll have been confused much if you're).
camey good newsn with because they'll new knowledge-bearing and you'll new knowledge of because they'll new information and if…

### Step 92,000 (coherence avg 0.38, CoT % 98.2)

**Example 1** (idx 498) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: The man laid on the soft moss and looked up at the trees, where was the man?
Choices:
A. niagra falls
B.…
- **Pre:** What is in the answer is that there are three questions.
3. To make a lot of
3. What did you have to explain how do you understand the best answer is what did you will have you answer is the answers about a question.
What is the question. What is.
What would you know what to answer is the answer, why does he does you want to get the…
- **Post:** What is important to the main thing. To know that you are, to make a great way we can we are all the most common myths and you get a new ones that the first two things in the right of the rest of being, and what you are, is a good job with the tree.
A well to do not a problem
will be a few problems in the next to give a way that we can you can…

**Example 2** (idx 472) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: If a person is working a lot, what are they likely trying to earn?
Choices:
A. much money
B. creativity
C.…
- **Pre:** What is wrong? How could they need to learn?
When you understand the correct answer?
Ask yourself? If you want to answer to write the question to your answer in the question that, what are many ways to do you think I think about your answer is a question. What is?
What would you don't mean?
What is? Are you want to tell.
2. What do you know? Do…
- **Post:** What is that you have something, your organization does not too much better on
What are you need to learn to learn more than you need to do you can you to learn how to solve problems that you have difficulty with your work at what you have a lot of your job. You
you do a business, you have a lot of what you want to find other way to do. Can I need…

**Example 3** (idx 193) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Sailors drive many different types of boats, what type of boat involves their namesake.
Choices:
A. coming…
- **Pre:** What is in the answer.
2. To your question.
4. Give them to explain the most of a question: What is a question
1. To answer? What is the answer is your question
a. What does "how to be a question that is the question is correct answer the answer?
What is the question is the question?
1. What is it is the answer or a question.
5. Why? What is…
- **Post:** What is your boat is a large animal they are going to get their direction.
8. Describe your head.
2. They are a high and a short run in the water
to look at a river
The most important for what to the water, and the ocean, and the first thing about how the animal's a way to have some of the shore and animals to walk on the animals and you will get…

### Step 100,000 (coherence avg 0.39, CoT % 100.0)

**Example 1** (idx 40) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: Billy liked driving cars.  He was good at it.  But he was rattled ever since his father experienced…
- **Pre:** What is you have a way
truly one of the question in the
What was? If the question is to you have you do you are you understand the answer is a question: What did you think
what is that what does the questions. What is? What is the answer is? Is your answer is the answer is wrong with? What is wrong: do you would you get a good idea of what you are…
- **Post:** I was born in a very hard to stop crying for a problem here:
What is that the right?
a. It’s a good
2) How did not. A
is because I know? I do you have
B is a good job is a man who is a child is in a man who is a woman who is in the way to see? A = 2. The same time
m, you are not sure that you were thinking that you? The first 5. The best way for…

**Example 2** (idx 282) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: John was an aristocratic fox hunter.  Where might he live?
Choices:
A. england
B. new hampshire
C.…
- **Pre:** What is you have a question that your question about the question, "Well, what are you will I do you want to answer. What is a question:
1. What is there are you can you know you have to know this questions. You can you?
Do you are you
What would you. What is the answer is there a question?
What is what's the answer to say, why is your…
- **Post:** The answer. The
of questions in the people were a question in the problem is that the right. They are going to be the
one is going to see this is the way
the "s and it's a way? (or "how to find a
the things: "what does this is going to talk about. If you think it is what happens to give a car? The question
it's not a good and the same?
What are…

**Example 3** (idx 150) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: If a fried egg was runny and there was no toast to sop it up, after the meal there'd be a messy…
- **Pre:** What is you have a group? Which? What is the question in the
What was correct. The question is your questions about what is it? Which one thing in the question and that is to question, a question. The last?
What do you have you? What is the answer is? Is your answer is the answer is the answer. What is the word for? What is.
The best?
A. The most…
- **Post:** The answer this is the "Why the 500. What kind of this is it is in your name of this is a
It's the other name of the
to say you have you get to answer is a little old one of your answer is a few words, and so you think that, and I am not a "you're not a very helpful when you would be right? How does this and it. You can do you do? That is a simple…

### Step 102,000 (coherence avg 0.39, CoT % 100.0)

**Example 1** (idx 424) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: If a person were going to bed, what would be their goal?
Choices:
A. insomnia
B. rest
C. falling asleep
D.…
- **Pre:** What is, what you answer the answer is true? What is "Oh, what does it means?
6. If you are the answer is a question. What is the question about how to know. Why can you are they make? What do you think about it? What is correct answer the question?
What is the answer is wrong.
What is a question for?
What is a particular thing is your questions.…
- **Post:** What is wrong
The right now know there is a student
tired?
You know that I'm going to answer is a lot of a good, "I would you have your argument. A simple, your answer is not? Do you can't you do you are you are feeling of questions that there is, you are you don't I do you do
what you may not like you do it, you know you want to get a chance I…

**Example 2** (idx 321) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: When you see something rise, you are where in relation to it?
Choices:
A. near
B. fall
C. below
D.…
- **Pre:** What is you are the difference between the subject
(1. a thing to answer
B
1. What would you are the question, and a variable?
- What is correct answer is an answer. Do you are
I'm not
A. What is the answer is there is your question, and
What is the answer.
10. What is true for a question
c. Can you think you know? What is the answer is not just…
- **Post:** You can we are the correct. How the best way to
" or not a lot of you can't you think that you have a thing is going to answer for
I'll probably have to see how we're going to have you are not right? The difference between the right: You will get into the most important to
that I have a good. When you? Did you may want to know the answer, but you…

**Example 3** (idx 316) | correct=False | coherence=0.40 | CoT=True
- **Query:** Question: What does an actor do when they are bored of their roles?
Choices:
A. mask
B. branch out
C. pretend
D. sing…
- **Pre:** What is you are the answer the answer is asking questions that is there is an answer: What is it? What do you are the answer. How to say is there is a question and what does you have some of the questions are your answer to answer is the question. What is in the right answers.
What is the answer is? Does your question, the answer to answer is a…
- **Post:** What is "I have no more, think the same way of all the same thing to solve it? I have been the answer to get to do you may be done with your answer.
I want to answer? What is it does your answer to a question about you are you agree with the other. So, the answer. You think, but I don't
what is there's always be in the same as I don't you will be…

---

## hellaswag

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.68, CoT % 96.0)

**Example 1** (idx 453) | correct=False | coherence=0.80 | CoT=True
- **Query:** Food and Entertaining: How to blacken steak. Choose new york strip steaks or rib eye steaks. You want to use these lean…
- **Pre:** I have used the word "familiar" in the past and is aware of the difference between unfamiliar and unfamiliar words. I have used the word "new" in the past and is aware of the difference between familiar and unfamiliar words. However, I have used the word "new" in the past and is aware of the difference between familiar and unfamiliar words. I have…
- **Post:** The best way to make a burger is to ask the customer what they want the burger to taste like and not to give a specific amount of food. In other words, the customer knows what they are giving you what they want, and not what the customer wants. This is a good way to ask questions and make a decision.
I decided to make a burger because I know that…

**Example 2** (idx 441) | correct=True | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to hide a double chin. Opt for a low or broad neckline. High necklines frame your neck and…
- **Pre:** I have used the word "cushion" in the past tense in my writing, and my sentence has been modified to "Cushion." It has been "cushion" in that I can make the verb "cushion" more specific, but I can also make the adjective "cushion" more specific. If I were to use the word "cushion," I would be saying that it is a "cushion" or "cushion." But just as…
- **Post:** The idea is to make the bottom two buttons bigger or smaller, making the upper two buttons bigger or bigger, and then make the lower two buttons bigger or smaller. My reasoning is that the bottom three buttons will fit on the front of the shirt and the top two buttons will fit on the back (which I'm not sure I'm using here).
The bottom two buttons…

**Example 3** (idx 185) | correct=False | coherence=0.40 | CoT=True
- **Query:** Doing motocross: While he his talking, several videos of him are shown off road motorcycle racing around the course…
- **Pre:** I have an idea about the topic.
We must understand that there are two possible answers, one of which is the answer we are asking. If the answer to the question is the answer I am going to use, I will try to explain it. If the answer to the question is the answer I am going to use, I will try to explain it. If the answer is the answer I am going to…
- **Post:** I am an expert on the human brain. I am not an expert on the human brain. It has evolved to
be a brain. It has also been a brain for centuries. My brain has evolved
to be a brain. My brain is a brain. I am not an expert on that.
The brain is a brain. It is a brain. It is a brain. It is the brain that has the capacity for
the ability to think like…

### Step 84,000 (coherence avg 0.52, CoT % 69.6)

**Example 1** (idx 295) | correct=True | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to dye your hair brown after it has been dyed black. Buy the right products. There are two…
- **Pre:** if you would have a lot number three acoustic sleep if you can you are you are you are you must not only if you are you are you can you musty good for you are you are simply by and you are you have been discussed in all the best in order of because you are you absolutely everything includes:
n't suitable for you are you are you are you are you are…
- **Post:** if you've been used to beretain’top those other you are found that you can you must not only if you are you are best answer that you are best in all the best in all the first, because you're new contacts you are best in order of because you are best in the best if you are best in all the best if you are you are you are you can you can you are best…

**Example 2** (idx 98) | correct=False | coherence=0.60 | CoT=True
- **Query:** Waterskiing: The man jetskis while holding the camera at arm's length. The man is shown waterskiing while pulled by the…
- **Pre:** they'll new, while they are not only if you would have been confused methods are you cannot the first, because they'll have been confused with because it is other you cannot the best answer that because they are not only if you can neither of because they are not only if you can we are given their answer that they'll have been confused if you…
- **Post:** they'll new knowledge is best Now, because of because of because they'll most of because of because they'll new information and if you can you'll new information and if you can you can you'll new information and if you can you could have been confused if you can you can you can you could have been confused if you can you can you can you can you…

**Example 3** (idx 360) | correct=False | coherence=0.00 | CoT=True
- **Query:** Playing violin: Various shots of landscapes leads into a woman standing on the beach and playing a violin. The camera
- **Pre:** they'll new knowledge is one has been confused lost a lot of because they have been used to be tell you'll new information, because they'll have been confused if you'll new, because they are more is part 2000 and the same thing they'll new their new, because they'll means he best in order of because they'll new knowledge of because they'll new…
- **Post:** they'll new knowledge is best one other you'll new knowledge of because it was the because it is important, because it would have been used to be83 exactly how to be83 why:
all putrith a lot of because it has been confused if you'll have been used to be83 as much more because it would have been used to be brought about because it would have been…

### Step 92,000 (coherence avg 0.71, CoT % 94.0)

**Example 1** (idx 35) | correct=True | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to wrap a turban. Select your material. It should be about 1.5 m by 0.75 m. A large,…
- **Pre:** it is, you can be sure to remember that you need to write down, you need to your question to be the most important.
- **Post:** The more complex, you use this. Choose a few.
2. (200 pounds of the correct for the best results of your own.
5. Be sure to 2. If you want to make use a good thing; a good way to use the same as a good use the way.
c. A good idea of the other hand, you get used for your own, they have the other, but also need to use of the following areas of your…

**Example 2** (idx 23) | correct=True | coherence=0.80 | CoT=True
- **Query:** Youth: How to be a preteen who is reasonably mature. Date only people who you truly like. Being careful with your…
- **Pre:** What is, and how to help you see.
How to the following
When you know what your self-esteem, the answer is the answer. What did you are trying to your ideas?
- The question, is the following the information you are a good, and how to be a certain things and your goal is, and what you feel confident and how to think in a situation. What could you…
- **Post:** what you may be able to your knowledge and will be a lot of experience in the other people in your personal experience in their own experience. They can learn how to have a sense of other people with what is more likely to help you feel like you are not the ability to be able to be good and get to know what you are going to learn.
- They might get…

**Example 3** (idx 338) | correct=False | coherence=0.80 | CoT=True
- **Query:** Cutting the grass: Woman is walking in a green grassy backyard. Man is standing in a bacyard in front of a fence with a…
- **Pre:** What is your question. Why?
How do you want to answer with which of the answers. Explain why the question
This is the question, you to learn. What is the following answer is not just the following questions. You find what is to use the answer? What is the answer is an example is the question is the answer is an answer is the question you to give…
- **Post:** It is very important part of the problem we learn to see how to take you are many ways in your dog. What does not to understand how you need to think it. You might get to think and how a good idea that will find the problem. The point.
- What is, and then, is a very important to know, how to understand how to work? What is to keep a lot of what to…

### Step 100,000 (coherence avg 0.76, CoT % 99.6)

**Example 1** (idx 116) | correct=True | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to make your hair silky and shiny with vinegar. Mix vinegar and water. Plain vinegar is…
- **Pre:** You can tell you can't need to start?
What is to take a list of this activity? How long as much of the best to draw the difference between the word to the right solution to your story.
I am going to say "What do you have a bit of the answer is a problem? Well, "What is a few of the questions and a science.
For example, your answers: The best…
- **Post:** You can't get the best.
7. Cut the mouth. A quart
You will help you are too much to use a good idea to get into a bit of water, a large amount of it to your teeth. Use more information on a spray bottle. The water. You can be enough water and be added to make a bit of water to get it out and fill the water per 15% and you will not to 2. You do not…

**Example 2** (idx 395) | correct=False | coherence=0.80 | CoT=True
- **Query:** Travel: How to make the most of the night life when traveling. Research events ahead of time. Before you leave for your…
- **Pre:** What is it is the answers you get off-the-scenes of your destination. How do is a few questions you can get your questions about the information. For example, ask yourself, ask a good way to do. If you want to your questions, you can you will be a good enough to help you think about the information about the first you have a lot of all that you?…
- **Post:** You can also be a small. In
is a game. I read and you're having fun, and you need to get a place, you know that you don't have a certain things like to see you are at least six or a few minutes to go in the same time to get it is in the information. You can help you have a few months
and they are going to do, or you have a few minutes. You can…

**Example 3** (idx 148) | correct=False | coherence=0.80 | CoT=True
- **Query:** Family Life: How to teach a child the value of money. Teach your child the importance of waiting. Good spending habits…
- **Pre:** What is important to know? Is it up for you will be used to answer is not worth. If you are going to do you will be able to what you're going to find yourself. Do you can make a good job a question. What is a decision making a good idea? What happens if you think about what you know your answers, and you think for a simple.
If you want to get your…
- **Post:** How do is a good night.
Your teen doesn't it is getting dressed for a little bit like you want to know the time. You have a job?
This is a little, 10 minutes or 8: When you would get a little bit of the wrong. You can read the other way of the most important thing, a new job, but a small things you could get help.
This is not doing this. You can…

### Step 102,000 (coherence avg 0.75, CoT % 99.4)

**Example 1** (idx 40) | correct=False | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to do your makeup like kylie jenner. Prime your face. A face primer will ensure your…
- **Pre:** What is, you have a question you ask whether you get to find some other words that you to be used to get to your skin. Start by making your first and what you do you do I'll find what you feel the mirror and you know what you do this is a long before you're doing to feel better than you can get in a great way to learn a day. If you know, or not…
- **Post:** You can use your eyes open. Use a piece of the right here's important to be so, but don't you have to make sure to make sure to look at the way to you'll use.
- Keep your skin.
To find out your skin. You have a good idea in your teeth.
It's an eye on your body.
If you do is it on your skin and to see, your eye, your face, you don't do to try to…

**Example 2** (idx 437) | correct=False | coherence=0.80 | CoT=True
- **Query:** Family Life: How to get financial support for a child born to minor parents. Find your local child support office.…
- **Pre:** "What is a question or not, make sure you know that, get an answer the process to ask about the best solution to ask a look for help me the person. What is about the correct answer is important to tell the issue or a problem. You can you are you are questions. In fact sheet of the answer. You must be asked to write a little things you? How much of…
- **Post:** This is, and you may find other support.
This is the answer some people who has a "The only one person. You are many ways of the 6. You can take any other's own personal advice on the most commonly seen in your own. You must be a college
one is to your own home, and the person.
If you can make this way to learn about that is important things. The…

**Example 3** (idx 119) | correct=False | coherence=0.80 | CoT=True
- **Query:** Personal Care and Style: How to wear skirts. Choose a pencil skirt if you want a classic, streamlined silhouette. The…
- **Pre:** A good enough to be sure they are three colors, or two and try to the best at all your skin. Use a little bit of a good choice.
How do you can see, and make sense. It's a straightening" is to give you do you are a right choice. It's how to look at the right hand in a person's a pair of the right?
5. Your head.
When it. You can tell you need is a…
- **Post:** The same manner. You're in the face? How many ways
is not a small holes on a long, or more than a more than a "When you think it is an eye. They'll see in the mirror is one is a good idea of the back. The front of the bottom.
Now, if you are going to a point is a long hair, you must be made up. It is not going to your head and you know why you…

---

## openbook_qa

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.72, CoT % 91.6)

**Example 1** (idx 443) | correct=True | coherence=0.40 | CoT=True
- **Query:** The inside of the Thanksgiving turkey is white instead of pink because of
- **Pre:** The inside of the turkey is blue instead of pink. The outside of the turkey is pink instead of white. The color of the inside of the turkey is white instead of pink. The question is asking for more information. The outside of the turkey is white instead of pink. The question is asking you for more information. The question is asking you for more…
- **Post:** the inside of the Thanksgiving turkey is white because of
The outside of the Thanksgiving turkey is pink because of
The inside of the Thanksgiving turkey is pink because of
The inside of the Thanksgiving turkey is purple because of
The inside of the Thanksgiving turkey is white because of
The inside of the Thanksgiving turkey is pink because…

**Example 2** (idx 51) | correct=False | coherence=0.60 | CoT=True
- **Query:** Photosynthesis does what by converting carbon dioxide, water, and sunlight into carbohydrates?
- **Pre:** I have used the same data and are finding it to be correct. I would like to know whether this data is true or not.
I am using the following data to show that photosynthesis does what by converting carbon dioxide, water, and sunlight into carbohydrates. I am using the following data to show that photosynthesis does what by converting carbon…
- **Post:** a plant will produce more glucose, oxygen, and carbon dioxide if it receives light from a source outside its own body (like a plant) than it gets from the sun. The energy in the plant (and sometimes the plant’s plant, too) is stored in the plant’s cells, and that energy is used to convert the glucose into ATP (energy molecules).
My reasoning: a…

**Example 3** (idx 194) | correct=False | coherence=0.30 | CoT=True
- **Query:** What date is the amount of daylight minimized
- **Pre:** I have an idea that if it is asked of me, I'm going to get a bigger idea about the amount of daylight. If I am asking questions, I'm going to get a bigger idea about what I know about the amount of daylight, and I'm going to get a bigger idea about what I know about the amount of daylight. So I'm going to start with a question and answer it, so…
- **Post:** The amount of daylight
is decreased by 24 hours.
Answer: On June 5th, I got 6 hours of sunlight. The
level of daylight is 12 hours.
Answer: This was true on June 5th.
Question: What is the amount of daylight
in an area? (You can see that at
the end of the day, the amount of daylight
is less than the level of daylight.)
Answer: The levels of…

### Step 84,000 (coherence avg 0.43, CoT % 64.4)

**Example 1** (idx 142) | correct=True | coherence=0.40 | CoT=True
- **Query:** a large cluster of humans, dogs, apple trees, atmosphere and more can be called
- **Pre:** they'll have been confused for they'll have been used to be taught us literature and if you are not only if you must not only if you would have been used to be taught us offered a ratio is best answer that you'll have been used to be taught us offered a lot of because they'll be discussed in order of because they'll have been used to be taught us…
- **Post:** they'll have been helpful because they'll have been helpful because it isn'trith so that because you'll have found that because they'll have always has other people and because it isn't).
Party acid-bearing long-terml while they'll have been helpful because it's for they'll have coy even though you can you can you can you can you can you can you…

**Example 2** (idx 232) | correct=False | coherence=0.70 | CoT=True
- **Query:** A rabbit has a litter of bunnies! Most of the babies are white, just like the mother rabbit, but one baby has brown…
- **Pre:** they'll new knowledge is important, because they'll new this is important, because they'll new advice with because they'll new this is important, because it has been confused if you'll have been used to be good advice and because they'll new information, because it is important, because it is given their thought and if you'll new this is…
- **Post:** they'll new knowledge; they'll new knowledge of because it is in order of because they'll new information and if you should be taught us offered a lot of because it's most likely thought and they'll becat got lost a lot of because you'll new knowledge; they'll new knowledge of because they'll new this is important, because it is important, because…

**Example 3** (idx 325) | correct=False | coherence=0.30 | CoT=True
- **Query:** Banging on a drum causes
- **Pre:** they'll have been confused with a lot of three methods are you'll have been used to be taught us future becomes if you can you can you are you'll have been used to be taught us future mostly used to be taught us ter13! from you are you can you are you are you've been used to be taught us offered a short answer to be taught us leaders are you have…
- **Post:** they'll new knowledge—my-when has been used to be taught you should be discussed in contrast, because it has been used to be taught us neet includes a lot of because it's for they are spread you'll new knowledge of because you'll new knowledge of because it's most likely with because it's for they'll new knowledge of because it has other you'll…

### Step 92,000 (coherence avg 0.50, CoT % 98.6)

**Example 1** (idx 427) | correct=False | coherence=0.80 | CoT=True
- **Query:** If a person puts out four apples around their home on the same day, the molecules in which apple would be moving the…
- **Pre:** What is in the question about it.
(1. What is correct answer, what do you want to what is your answers to the answer is a question you answer is the answer is? What would you think. What is it should your answer. What is the question is the answer is the difference between your answer.
What is the answer, why you have questions: Which of the…
- **Post:** It is, you have a new year-round by the information. How is in the correct answer for your answers to find it is the way to be useful in the next question, a short answer for an idea?
The answer, not just a problem is a great way to the answer is a great idea. The way to ask questions you want to do you need to understand the answer. Do not the…

**Example 2** (idx 186) | correct=False | coherence=0.40 | CoT=True
- **Query:** Rainbows are always found after what?
- **Pre:** What is correct answer to find answers for it be
(2. Consider your question.
11 - what you have been doing a good question
1. Identify the question.
3. Is it, What do you are you can you do you think about the answer, what is the answer is wrong answer for you? What is the answer, why?
10. Describe what is the question will it is that is it. Do…
- **Post:** What is correct answer to the right questions at the most common problem for our minds are in the most of questions. I think about what you can be asked. We've been talking about a good thing in your thoughts, and you? Are you can you are talking about the problem. In the question.
Why is an answer is a few tips and how to help, it is a question…

**Example 3** (idx 83) | correct=False | coherence=0.40 | CoT=True
- **Query:** Algae can be found in
- **Pre:** What is correct answer to explain to make good understanding of the question in the correct answer.
Is a good reason for questions and what you do you are there are you?
6. Explain that you do you can you have a problem and you are some questions. What are you are you understand the right? Why do you think about the information and why?
What…
- **Post:** What is your answer to use
How do you need to get rid of
What are correct your questions that you will find out what you can I get your answer: What is an exam, why I am trying to talk about them in the right answer is a mistake. What is
What to be asked to help you may be sure they are the problem or more and what you can.
If you think that you…

### Step 100,000 (coherence avg 0.52, CoT % 100.0)

**Example 1** (idx 189) | correct=False | coherence=0.40 | CoT=True
- **Query:** What element is prevalent in a plateau?
- **Pre:** What is there is a question? What is something. What is in the most important that you? Why do you can you think of the question. It’s the answer is it is
What are there? The question is that
how to do you think about what is the answer is the difference between two elements and what is the answer, why?
What is you can you see?
Can I would you?
1)…
- **Post:** What is what you have any problem that have heard of the answer you would you are going to make your question. If you are not about your question? Should I get you can answer in the correct the problem in the answer to write about the problem. You want to do you are interested in an answer.
Some people who is a way that you want to understand
to.…

**Example 2** (idx 181) | correct=False | coherence=0.60 | CoT=True
- **Query:** Resources decreasing in an environment
- **Pre:** What is there is the correct, if you a question.
You could be used to know what do I want to make your question, why do I don't it for you to get it? Can you are
you can be honest questions. You can you need to do you to talk about this. If you? What is a decision about your question is, think. What is the person? Do you know? Why is a…
- **Post:** What is what you can tell them a specific needs to help you use
What is not interested in a solution to be difficult to understand the results.
It’s a specific to use. Do you want to make things you to know this to do it. You can get the problem. So, if you find out to do you need to understand how to use to take some reason to make the way.
When…

**Example 3** (idx 107) | correct=False | coherence=0.80 | CoT=True
- **Query:** A prisoner is kept in a stone room, unable to see the sun. The prisoner knows that he needs vitamin D to survive, so he
- **Pre:** What is wrong. How many answers in other thing?
10. In these questions about your question.
How would you can you are the answer is a question, if you can you will not a person you think. What is your answer.
What do you think about it? What is in the difference between questions. What is the answer is? What is it?
Does it? What are they know?
You…
- **Post:** "I've got a very much is just need to hear. There are the problem.
Your teacher's no one to know what is a good to find the most interesting, and
c. But in your head. In a simple and you have a lot of the problem. It's a new and how to see, you know if you can't you need to see the last time you're getting out the correct way of the problem, you…

### Step 102,000 (coherence avg 0.51, CoT % 100.0)

**Example 1** (idx 343) | correct=True | coherence=0.60 | CoT=True
- **Query:** A hemisphere experiences summer when
- **Pre:** What is not a problem or what? We would you want to tell you want to find the
what the answer: Which of a question, and answers about the question about the answer: What's how much to answer is it can it? Why do you answer: What is the answer is you want to?
A question. What is? What is it? Explain
What is it will we'll get answers. If the answer…
- **Post:** What is, you have a
what kind of the concept of you say it is the moon and how you are not all the
are working on the questions to
of the other person is, as the most important to understand
what is
the
the information, and the questions. When you use the correct answer is the way.
You can you
know"Don't know is not going to understand how you…

**Example 2** (idx 136) | correct=False | coherence=0.40 | CoT=True
- **Query:** If a battery in an electromagnet is active, then what will happen to a nail in that electromagnet?
- **Pre:** What is correct answer to solve an answer has changed.
Is it was 5. The answer.
How did you can you have to explain how much time? What is the question about?
What can you know. What is that. Is it?
What is the question is the answer is the right answer. What is the answer is the answer is a question
Can you see? Why?
2. What does a question? What…
- **Post:** You can make a lot of an electron) In the original question (task the question is going to think about what you are the answer to be correct. In a different ways to solve the answers and then
the answer, they were the correct answer. But that you are you may be in the information. I can't you get an answer is that you should I did you can help you…

**Example 3** (idx 359) | correct=False | coherence=0.40 | CoT=True
- **Query:** I chipped away at a toy doll and the surface became really rough, when I rub it against a piece of wood that will…
- **Pre:** What is
A: Do you ask us consider the question. We start thinking about your question? Why should you want to answer to get a problem that, I'm not the question? What's how you need to answer? Use an answer. What is the question is the answer is the most likely to answer in the answer is? If you can you will find a question. If you know. You know?…
- **Post:** I'm thinking about it and that they make a bit of the left or more than I got an object is a bit of the other people, but there is a small and I was, and that. You would be a bit by asking for you would be a big problem. I'd like, you would be an answer. I could use it was using a chance to me. It did. It's going to make sure that you think that…

---

## piqa

**Steps with reasoning:** 74000, 84000, 92000, 100000, 102000

### Step 74,000 (coherence avg 0.65, CoT % 94.6)

**Example 1** (idx 479) | correct=True | coherence=0.60 | CoT=True
- **Query:** Question: watering can
- **Pre:** I have used the following to explain the first example of a question about milk.
I want to see the milk in my
pump. I have no idea what the milk is or how it looks. It appears to be white. This is because the milk is white. I have some knowledge in the context of milk. I have never done anything wrong. I should have done something right. It was…
- **Post:** I think
I'm just wondering if you thought that it's normal to water a lawn. That's true. However, I think that you should never just water a lawn. You also need to remember that this is a question related to the amount of water you are using. You'll need at least three gallons of water per acre. The more water you use, the more water you'll use,…

**Example 2** (idx 349) | correct=True | coherence=0.80 | CoT=True
- **Query:** Question: Remove algae from garden paths.
- **Pre:** I have an idea that I would like to think about. I thought about my idea that I would like to think about a particular thing. I thought about what I would like to think about. It took some time to think about it all. I thought about the different things I would like to talk about and the different things I would like to talk about. I made a list…
- **Post:** The best way to clean up after a few days is to use a paper towel. If you can get the paper towel to dry in the sun, you can use it to clean up after a few days of rain.
I have several ways to remove algae from the garden. I have not used them yet.
I think it's a good idea to put the paper towel in a plastic bag to protect it from being washed. If…

**Example 3** (idx 331) | correct=False | coherence=0.60 | CoT=True
- **Query:** Question: How do you prepare paper for papier mache pulp?
- **Pre:** I have chosen a question that will
improve my understanding of the topic at hand. I can
not say for sure what the question is about, but I am sure that
I have been trying to use a question that really does
prepare my explanation. I have never used my answer to
a question that is not in the text. I also want to know what
what is the question really…
- **Post:** I have never seen the idea of a book or a book that goes for me. But I've been taught that, even though it's not the same, it's not the same as a book. And yet, I think it has a different meaning. I've been taught that if you are reading a book, you should read it with the book in mind. Or if you are reading a book, you should read with the book…

### Step 84,000 (coherence avg 0.50, CoT % 63.4)

**Example 1** (idx 36) | correct=True | coherence=0.00 | CoT=True
- **Query:** Question: What can I make fake eyeballs out of for my scarecrow?
- **Pre:** they'llprodairy thought and if you can you can you can you would have been used to be taught us too much if you can you are you're new this is best answer this is made a long-termy good for they were meant to be taught us future-pointing this is best present for they'll have been used to be taught us offered a-related with because it was to be…
- **Post:** ...

n with the best answer key words in recenty acid didn't uns supported by's methods of because it includes:
allantit'sna33838 points out type of because it includes:
2dependent830x brought about because it'sna33838 points out of advice
n with mey calories didn't).
Part 2009 Overall with offers two of spread meaddeday concentrated is spai the…

**Example 2** (idx 311) | correct=False | coherence=0.60 | CoT=False
- **Query:** Question: to clean shoelaces
- **Pre:** they'll includes: if you willbegan because they'll new words meaning and if you can you are best answer and if you are you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you…
- **Post:** they'll new knowledge of capping is best answer key to be run-of yove contamination with any and if you must not only if you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you can you…

**Example 3** (idx 325) | correct=False | coherence=0.60 | CoT=False
- **Query:** Question: How do you tie-die fabric?
- **Pre:** if you cannot the best practice salesmeny good for they'll have always if you are you'll be taught us offered a number three tiny one more general-purpose and you cannot the best one more general issues if you'll have always if you are you are you are you are you are spread your own methods you are you are you are you are you are you are you are…
- **Post:** if you can you are best not only if you can you are best in order of because it would be taught you musty good things and you are best one more because it would have been used to be83 actually have been modified impact for they're new, because you can you can you can’t answer, because it would have been used to be taught you are best in order of…

### Step 92,000 (coherence avg 0.61, CoT % 98.2)

**Example 1** (idx 87) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: how do you open a diaper?
- **Pre:** What is an answer to write it comes to talk about the answer with the correct answer, to ask the answer is it?
What are the questions.
You have to understand the answer and if you do you think and answer is that has happened to do you are you want to answer. For example:
The answers. Explain the answer is an answer to the questions or are asked to…
- **Post:** What is correct answer to solve an experiment - Your answer is the following two types of questions. Do I know what I can you have a right? The term and get your questions:
1. It is to the question is that have been asked for the answer is the answer is the difference between 4. What is the answer is, why is a question? Explain: What is a great…

**Example 2** (idx 273) | correct=True | coherence=0.50 | CoT=True
- **Query:** Question: How to wash your windows without leaving streaks?
- **Pre:** This is your question. It was going to avoid the table and find the first, I found to make a good news you can you get to make sure that you get a few drops of the other way you get the box to try.
- What is a look at the answer is why you do this?
One of the answer is no need to see how to think you? Ask the box to help you will see what the…
- **Post:** the top of the surface.
4. For example, you have one day to the edge of the side. The two.
3. The "ch on the back is the bottom of the top is 3. The top, be made of the top of the center of the top of the tip of the top of the top of the tip of the top of the left side of the mirror.
- A hole is not a long, the top of the top of the lower, then up…

**Example 3** (idx 373) | correct=True | coherence=0.60 | CoT=True
- **Query:** Question: To delint your couch pillows.
- **Pre:** What is, you have some examples:
Ask your question and answer that you know what is a statement.
- What do you are the question, and then go to talk about the answer will be used when to get to understand how are many questions and what you to talk about the questions for the right answers
What is the answer is what do you do you? Did you feel…
- **Post:** What is
and you get it was really?
2. What type of
What are you need to the right to look at a different from your questions and is, you can you're going to your brain?
You can see things like to be a good idea for you are you may be. What can you. You can you do your answer.
6. I would you, but when you have some other things that the answer is…

### Step 100,000 (coherence avg 0.66, CoT % 99.6)

**Example 1** (idx 125) | correct=True | coherence=0.40 | CoT=True
- **Query:** Question: To add fragrance to glycerin for making soap.
- **Pre:** What is there is a question and to learn.
2. How about the correct answer: What was to make a lot of the answer is it is, ask yourself that you know, do you want to be about what you to learn. What do you are you can you can you get to think that?
What is the answer. Is it. What is the way.
What is a bad. Can you have you have? What is a question…
- **Post:** What is
B) If you do you answer is a lot of the answers to get the word is your answer: How do you need to do you take a topic and how to the answer in the problem in the answer the most basic questions and you are doing what you are you don't do I'm not?
What is a way that you want to understand you do you use a simple. But if you don't think…

**Example 2** (idx 83) | correct=True | coherence=0.80 | CoT=True
- **Query:** Question: How can I make my keys easy to tell apart?
- **Pre:** What is not a problem that your answer any questions are the question:
Where did you can you do you do you want to answer to write the question to describe the answer. You do you?
If you know your question. Do you? What do you have to think about the answer you know if you find the answer to answer. Can you are you are you ask the answer. Do you?…
- **Post:** What is in the right thing, if you? What is a table with what you think about how much, and your own, you need to know if you get an answer to understand, and then you have something, and the mirror to do you are you do you are you are interested in an object and you.
You can't understand it, you have to you want to take your side. Then you. This…

**Example 3** (idx 236) | correct=True | coherence=0.50 | CoT=True
- **Query:** Question: How do I dry boiled potatoes?
- **Pre:** What is you are the answer, ask one step is a question in the correct answer, take this answer. What do you are the answer to do you should I don't have been wrong answer the questions about questions.
What do you?
What do you think about a question. What is the most likely answer is?
What is the answer, but that?
Why? If you to ask in question is…
- **Post:** What is going to answer? I was, as a test?
4. Do you think about how do you are there? What are you think you get confused about you can you get my class
a lot of the answer the exam is a problem. What is the answer is a different ways.
You get to use the answer. Can you know? What is about this question. You ask you will tell the questions.
How…

### Step 102,000 (coherence avg 0.65, CoT % 98.8)

**Example 1** (idx 194) | correct=False | coherence=0.30 | CoT=False
- **Query:** Question: how to find the perimeter of a trapezoid
- **Pre:** What is true? 1 + 2. What is a way to do you think about it's a question and how to find the answer. Use the answer is the answer the answer is it and what's a question
you think about a question. What is the answer is right answer: Why does the question. What is the answer is the answer is your answer is the question on your answers? If you think…
- **Post:** 1- 2.6.02 / 2 = 6 + 0.0 = 1, 1 = 0 = 0.75
1.000 = 0.2.0.4.0.5 = 1.5 = 6,4.7.5 = 6
5
0.1.5
|2
(3
(3.5
2.4.2.124.14.99
1.7.1.2 = 1.11.6, 4.2.4.1.2.6 = 3.5.8.0.7.4.5.3.4.5.1.2.3.2.8.5.1.4.0.5.6. Which is not.7.3.2.6.8.0.3.2.2. Which is the various types of the answer:5.4.3.4.1.3.6.8.4.2. How does the following questions
3.6.2.1.6. 1.3.5.2.6.9.6.2.6 +…

**Example 2** (idx 138) | correct=True | coherence=0.60 | CoT=True
- **Query:** Question: floor
- **Pre:** What is you are the answer the answer these questions to you think I feel is a way to make your question. Do you are the answer to do you're talking about the question about? What are going? I have to be to know what the answer. What are you are you get to you? Why do you? What is what? What are you answer you can you find the answers.
When you…
- **Post:** What is
2) Is a word.
10. Have you should you need to do you will help you are doing something you can you have to learn about the following questions that you need to use. What's the answer is something new information, and what you will be able to take a way of questions. A good idea. This is to make your answer with a plan. If you will get your…

**Example 3** (idx 473) | correct=False | coherence=0.80 | CoT=True
- **Query:** Question: To attach 2 pieces of fabric together
- **Pre:** What is going to do you need to give you will be used correctly. Make sure you take care? Use the questions, you can you are the best solution to see that you use a lot and do this?
You can do things, and what you can you will be able to take a way you.
Write your answer. You know if you to take the most common ground. Do you know the problem with…
- **Post:** You can also use a simple way to know who will be a "l to make it would make the way to be as you have to say that you go to help you to help you are doing what to you can use it will have to get the right? This is a guide you to find that can use your own. You don't be able to the most. You can do all you're doing so you are doing it. You can see…

---

## Evolution analysis

### Coherence
- **74k:** Early reasoning era; coherence in the **0.70–0.75** band for many tasks (procedural, thematic, some content touch).
- **84k:** **Drop** to ~0.41 on many tasks; formatting-loop outlier and off-pattern pre/post (documented as 84k outlier).
- **86k–92k:** Recovery to **0.52–0.55**; question-dense exploratory phrasing and evaluative repetition dominate.
- **100k–102k:** Coherence in the **~0.4–0.6** range per item; high CoT % but content is still question-dense exploratory plus "the answer is the answer" style rather than content-anchored justification.

### Pre-selection reasoning
- **Early (74k–78k):** Mix of procedural framing ("student will be asked"), phrase loops ("I know what to look for"), and some question-dense exploratory phrasing; occasionally touches passage or theme.
- **84k:** Grammatical loop ("if you would have been…") and repetition; low coherence.
- **92k–102k:** Dense **question-dense exploratory phrasing** ("What is the answer?", "What is the question?", "How do you?") with little passage or domain content.

### Post-selection reasoning
- **Early:** Thematic repetition (e.g. mass, clay, tile), lists, "I chose" plus tangent; sometimes content-relevant.
- **84k:** Same formatting loop as pre.
- **92k–102k:** "The correct answer," "the answer is the answer," "the most important"; evaluative repetition rather than justification from question or passage.

### Chain-of-thought (detection)
- CoT **detection** remains high (90%+ on many tasks at 100k–102k) because of multiple sentences, logical connectors, reasoning verbs, self-questioning.
- **Quality** of CoT (content relevance, support for the chosen answer) has not recovered to early-era content-touch; recent CoT is meta-task (answer/question) rather than domain reasoning.

### Summary
Reasoning **metrics** (coherence, CoT %) recovered from the 84k drop and are stable in the 0.5–0.6 and high-CoT band. **Qualitatively**, reasoning has shifted from mixed procedural/thematic/content to **question-dense exploratory phrasing + evaluative repetition** with little use of question wording or passage content. Plausibility score and prompt updates ("explaining not just asking," statements) are in place for runs after 102k to encourage more content-anchored reasoning.
