# Chain-of-thought patterns across the last 15 runs

**All benchmarks** — summary by step, reasoning samples (82k / 84k / 86k to highlight outlier), and **84k treated as outlier**.

---

## 84k as outlier

We treat **step 84,000** as an outlier. Across benchmarks, 84k consistently shows:
- **Lower CoT %** (often a sharp drop vs 82k and 86k)
- **Lower avg coherence**
- **Fewer `multiple_sentences`** and sometimes different indicator mix

So when reading the tables and samples below, compare 82k → 84k → 86k to see the dip and recovery. Pattern: structure (CoT indicators) and coherence drop at 84k, then plateau at a new level after.

### 82k vs 84k vs 86k (all benchmarks)

| Task | Step | CoT % | Avg coherence |
|------|------|-------|---------------|
| agi_eval_lsat_ar | 84000 | 87.8% | 0.32 |
| agi_eval_lsat_ar | 86000 | 91.7% | 0.37 |
| arc_challenge | 82000 | 98.2% | 0.66 |
| arc_challenge | 84000 | 65.6% | 0.41 |
| arc_challenge | 86000 | 99.0% | 0.52 |
| arc_easy | 82000 | 97.8% | 0.67 |
| arc_easy | 84000 | 64.8% | 0.41 |
| arc_easy | 86000 | 98.2% | 0.49 |
| boolq | 84000 | 78.0% | 0.25 |
| boolq | 86000 | 92.0% | 0.35 |
| commonsense_qa | 84000 | 66.0% | 0.34 |
| commonsense_qa | 86000 | 98.6% | 0.38 |
| hellaswag | 84000 | 69.6% | 0.52 |
| hellaswag | 86000 | 96.6% | 0.73 |
| openbook_qa | 84000 | 64.4% | 0.43 |
| openbook_qa | 86000 | 99.0% | 0.49 |
| piqa | 82000 | 97.4% | 0.66 |
| piqa | 84000 | 63.4% | 0.50 |
| piqa | 86000 | 97.2% | 0.61 |

---

## agi_eval_lsat_ar

**Steps:** 66000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 66000 | 27.39% | 51.3% | 0.30 | 0.38 | multiple_sentences(189), logical_connectors(67), reasoning_verbs(45), self_questioning(42) |
| 68000 | 24.78% | 19.6% | 0.12 | 0.25 | multiple_sentences(58), step_indicators(27), logical_connectors(25), self_questioning(5) |
| 70000 | 26.09% | 90.9% | 0.73 | 0.35 | multiple_sentences(227), logical_connectors(182), step_indicators(164), self_questioning(111) |
| 72000 | 25.65% | 86.5% | 0.59 | 0.35 | multiple_sentences(221), logical_connectors(152), step_indicators(90), reasoning_verbs(84) |
| 74000 | 26.96% | 73.9% | 0.54 | 0.34 | multiple_sentences(203), logical_connectors(139), self_questioning(81), reasoning_verbs(80) |
| 84000 | 22.61% | 87.8% | 0.58 | 0.32 | logical_connectors(230), step_indicators(171), reasoning_verbs(94), multiple_sentences(33) |
| 86000 | 22.61% | 91.7% | 0.75 | 0.37 | multiple_sentences(222), step_indicators(205), logical_connectors(176), reasoning_verbs(92) |
| 88000 | 22.61% | 91.3% | 0.73 | 0.35 | multiple_sentences(230), step_indicators(204), logical_connectors(173), reasoning_verbs(76) |
| 90000 | 22.61% | 92.6% | 0.75 | 0.37 | multiple_sentences(221), step_indicators(198), logical_connectors(186), reasoning_verbs(85) |
| 92000 | 22.61% | 100.0% | 0.77 | 0.38 | multiple_sentences(230), step_indicators(210), logical_connectors(190), reasoning_verbs(82) |
| 94000 | 22.61% | 90.4% | 0.75 | 0.36 | multiple_sentences(226), step_indicators(198), logical_connectors(185), reasoning_verbs(93) |
| 96000 | 22.61% | 97.0% | 0.73 | 0.37 | multiple_sentences(229), step_indicators(199), logical_connectors(168), reasoning_verbs(86) |
| 98000 | 22.61% | 94.3% | 0.76 | 0.36 | multiple_sentences(224), step_indicators(204), logical_connectors(182), reasoning_verbs(86) |
| 100000 | 22.61% | 90.9% | 0.81 | 0.38 | multiple_sentences(230), step_indicators(207), logical_connectors(203), reasoning_verbs(117) |
| 102000 | 22.61% | 100.0% | 0.83 | 0.39 | multiple_sentences(230), logical_connectors(209), step_indicators(208), reasoning_verbs(117) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 66000

**CoT true:**
> The best way to learn vocabulary is to apply it to a new situation. You can apply it to any new situation by doing it yourself. I have done this in some of the following situations…

**CoT false:**
> The best way to learn vocabulary is to apply it to a new situation. The best way to learn vocabulary is to read, write and speak in new ways. There are many ways to learn vocabular…

---

#### Step 68000

**CoT true:**
> The color of the rug is 50% what? How do I know?

**CoT false:**
> A

---

#### Step 70000

**CoT true:**
> B What is a B A: B A is for B Q: If a person’s go to a party then it is for them to vote in Q: If a person’s go to a party then it is for them to vote in Q: If a person’s go to a p…

**CoT false:**
> D To determine the number of servers that will be set for a given request, I used the average of the number of servers that will be set for the three clients. The number of servers…

---

#### Step 72000

**CoT true:**
> I have four students, and one of them is a researcher. We now know that each of the four students is in the green group. I am having difficulty with this assignment because I am no…

**CoT false:**
> The carpet is made up of colored threads. The colors that are used in the carpet are gray, green, and brown. The color of the carpets is red, yellow, and blue. The color of the car…

---

#### Step 74000

**CoT true:**
> A Juan, in a game, is assigned to a red team (the green team) because he is assigned to a red team. I decided to assign him to a green team because I believe it is better to assign…

**CoT false:**
> The carpet is woven according to the following rules: The carpet is woven according to the following rules: A The carpet is woven according to the following rules: A The carpet is …

---

#### Step 84000

**CoT true:**
> they'll have been used to be83 made a lot for they'll have been helpful is best if you would have been helpful because they'll have been helpful because of because they'll have bee…

**CoT false:**
> if you cannotation and if you can you can you can you can you can you can you must not only if you can you can you are best one more because you can you can you are best in order o…

---

#### Step 86000

**CoT true:**
> The first 1:1-4.3. A. When you need to a a. What is in the other hand, and 8, and the team. This is a team members are some of the team have an example, the other team will be a tw…

**CoT false:**
> 1 to the same day is important element of the question is one-third of the 2 and a large number of the same time, 2.<|bos|>

---

#### Step 88000

**CoT true:**
> The first one of a single day or all the game is the right time and the group of the same day, I can be able to you can have the one of the two sides of the game for each day. The …

**CoT false:**
> 1 - 2. In case? Does the middle of the exact. The same as "the last 5- 2. The two.4. You can be made a string. In 12. The 21- 3. The following words, 1. 7th - 12: 1.1. The second 1…

---

#### Step 90000

**CoT true:**
> The group that the other people. When choosing a group of the 6) and is a large, we are going to the other three dimensions, or a group of the team members of the most part in fron…

**CoT false:**
> 2018, and two or four more than 11:<|bos|>

---

#### Step 92000

**CoT true:**
> The group. The team member of the members of the team is working with 1. The three questions. The most popular name, the other team and five groups that the team and their own uniq…

---

#### Step 94000

**CoT true:**
> The group that the team are interested in the name of the group: Two teams, you have an expert The most likely to be a little bit of the team member of the one with the same person…

**CoT false:**
> The color are used to see a way to illustrate the upper right here to a great example, 2. The other, and white, white. There are usually not a little or dark brown paper on one han…

---

#### Step 96000

**CoT true:**
> The group and the team member of the new members of the team from the same group to tell a member of the same way to be able to be more closely related to the team has three groups…

**CoT false:**
> "I'll be able to do not yet this is the same note in order to be one. It's a new "I am the key.<|bos|>

---

#### Step 98000

**CoT true:**
> 1 - 2. If you think this is the first thing I would be very useful. If it is very much as the same thing that a white, we are a single animal, I think of our own, I believe this is…

**CoT false:**
> The group and the team member of the end of the team.<|bos|>

---

#### Step 100000

**CoT true:**
> The group and the team. -5-year-old son of the right-5. What is one, is a good thing that is a woman, who are very specific problem. When it is, but you must be a member of all the…

**CoT false:**
> 1% of 15000. All the same as possible causes, 5. This was a 4 weeks. 6,000 pounds, 4.000.8 years ago the same time to 6. 1.0.5.5.5 million.750.5.5.4.3.2.0.5.050.000.8% of the avera…

---

#### Step 102000

**CoT true:**
> The group and the team. 4. At the group is the questions (3. 2. A. The other hand, you are on a 3. When you can get the group and one side of the two individuals of the team is the…

---


## arc_challenge

**Steps:** 74000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 74000 | 28.60% | 93.6% | 0.67 | 0.73 | multiple_sentences(490), logical_connectors(423), self_questioning(280), reasoning_verbs(241) |
| 76000 | 27.80% | 97.6% | 0.74 | 0.75 | multiple_sentences(496), logical_connectors(476), self_questioning(299), step_indicators(229) |
| 78000 | 29.00% | 97.4% | 0.74 | 0.74 | multiple_sentences(495), logical_connectors(457), self_questioning(316), step_indicators(249) |
| 80000 | 27.20% | 98.0% | 0.74 | 0.75 | multiple_sentences(494), logical_connectors(449), self_questioning(329), step_indicators(242) |
| 82000 | 26.40% | 98.2% | 0.83 | 0.66 | multiple_sentences(494), logical_connectors(478), self_questioning(353), step_indicators(331) |
| 84000 | 25.40% | 65.6% | 0.44 | 0.41 | logical_connectors(490), reasoning_verbs(214), multiple_sentences(147), step_indicators(119) |
| 86000 | 25.20% | 99.0% | 0.91 | 0.52 | multiple_sentences(497), logical_connectors(478), self_questioning(458), reasoning_verbs(443) |
| 88000 | 26.00% | 99.2% | 0.90 | 0.54 | multiple_sentences(496), logical_connectors(476), self_questioning(459), reasoning_verbs(445) |
| 90000 | 24.60% | 97.8% | 0.86 | 0.55 | multiple_sentences(493), logical_connectors(468), reasoning_verbs(404), self_questioning(398) |
| 92000 | 25.20% | 98.4% | 0.87 | 0.55 | multiple_sentences(496), logical_connectors(472), self_questioning(416), reasoning_verbs(405) |
| 94000 | 23.80% | 98.6% | 0.84 | 0.56 | multiple_sentences(500), logical_connectors(455), self_questioning(409), reasoning_verbs(387) |
| 96000 | 24.60% | 97.4% | 0.83 | 0.57 | multiple_sentences(496), logical_connectors(447), self_questioning(401), reasoning_verbs(394) |
| 98000 | 25.40% | 96.6% | 0.80 | 0.56 | multiple_sentences(493), logical_connectors(435), self_questioning(402), reasoning_verbs(383) |
| 100000 | 25.80% | 99.2% | 0.89 | 0.56 | multiple_sentences(500), logical_connectors(477), reasoning_verbs(455), self_questioning(441) |
| 102000 | 25.60% | 98.8% | 0.88 | 0.55 | multiple_sentences(500), reasoning_verbs(461), self_questioning(459), logical_connectors(445) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 74000

**CoT true:**
> I have no idea what the mass of the whole apple is. Can you describe the difference between the whole apple and the part of the apple? Answer: When you measure the whole apple, you…

**CoT false:**
> Plants can live without water. In order to describe the animal's knowledge of water, I need to know how it works. I can understand how it works, and I can read the language in whic…

---

#### Step 76000

**CoT true:**
> The mass of the entire apple is 23.2 grams. Question: A student has a piece of cake. It is 2.5 grams long. The mass of the whole cake is 0.9 grams. Question: Which of the following…

**CoT false:**
> the number of valence electrons is A. 2s2 – 2p2 B. 2s2 – 2p3 C. 2s2 – 2p4 D. 2s2 – 2p5 I chose: the number of valence electrons A. 2s2 – 2p2 B. 2s2 – 2p3 C. 2s2 – 2p4 D. 2s2 – 2p5 …

---

#### Step 78000

**CoT true:**
> The mass of the entire apple is 26.2 grams. (The student is now being asked to identify the different types of apples. They will be able to state the mass of the whole apple, the v…

**CoT false:**
> A protein is made of amino acids. Only amino acids are needed. Answer: A protein is made up of amino acids. Only amino acids are required. Answer: A protein is made of amino acids.…

---

#### Step 80000

**CoT true:**
> The mass of the entire apple is 1/3 of the mass of the whole apple.  (1913 - 2000) A British physicist, mathematician, and political leader, born in 1876 in London but later came t…

**CoT false:**
> The only way to test for the presence of molecules is to use a - without using a - with a - with a - with a - with a - with a - with a - with a - with a - with a - with a - with a …

---

#### Step 82000

**CoT true:**
> find the ratio of mass of an object To make this step even easier: I estimated that an average decision needs to involve 3 parts: discovery, observation, evaluation.  | use Note : …

**CoT false:**
> The momentum of the baseball during m/s is the most probable force known force. The most probable cause is that the through velocity in this case is the same as before the collisio…

---

#### Step 84000

**CoT true:**
> they'll have been confused methods of because it greater because it would have been best answer that because it'll start thinking that because it includes: - spread is the best ans…

**CoT false:**
> they'll new knowledge of three important, because it'll have been confused for you can you can you should not only if you can you can you'll have a lot of because it'll have been h…

---

#### Step 86000

**CoT true:**
> What is correct answer to find all the formula that the idea that each of the correct? Now let us? What would be the correct answer. What is going to determine the correct answer i…

**CoT false:**
> What is what you can help with these days they are thinking.<|bos|>

---

#### Step 88000

**CoT true:**
> What is it is a particular object's where the most important to describe the question is that the way that you can use this is a bit of a different from the difference between the …

**CoT false:**
> What is your answer to your child should help you need to get their natural environment, what you think that are you need to do not understand how you want to think about the best …

---

#### Step 90000

**CoT true:**
> What is why the answer is in the problems in the size of the root, and why the question, the correct the questions. What is the answer is used to describe the answer is. What did y…

**CoT false:**
> What is correct answer to tell your brain may wonder if you can help you want to do not a lot of the same time to find the answer to see if you to determine what you don't find it.…

---

#### Step 92000

**CoT true:**
> What is correct answer to explain. When you to the answer to use the other words in the same thing. The correct answer is a few questions, we have a b) How would you want to answer…

**CoT false:**
> 10: 1. What’s possible to 30 minutes is one to 5. This means it is to 100. If the right one end of the water that one of 20 seconds or 1000 gallons and 2. The result in the 100. 3 …

---

#### Step 94000

**CoT true:**
> the answer for the correct answer in the fruit the answer to the following text of the other hand and then you are used to the correct answer to a problem. How is the answer: how t…

**CoT false:**
> 1.5) are of the difference between the same for the energy, and 6, and 5 times the mass of the same frequency.4.7. 4.7.4 - 1.112.6.5.1.5.25.1.2.7.5. 10.8.109.5.4.2.2.6.6.5.5.12.6.5…

---

#### Step 96000

**CoT true:**
> the correct answer is a rule. Why is. The answer to use the right answer. To get to explain the right answer is a answer. The answer. What is the answer is it is true The differenc…

**CoT false:**
> The answer for the - How could possibly find the area.<|bos|>

---

#### Step 98000

**CoT true:**
> the correct answer is a rule. A pair of the "The number of the answer. • An object the difference between the correct answer is a correct answer is the answer is in the answer to e…

**CoT false:**
> 1.5) are used to an elementary particles of atoms have a neutron, 1.2) The amount of the electron, the electron's 1.5.6.5 × 10) = 0.6.4.5.1.5.7.1.3.1.5.0.4.4.14.5.4.3.3.2.4.5.5.6.2…

---

#### Step 100000

**CoT true:**
> the correct answer is a single, and the process of the answer (this is the question is true. It is correct answer is a point in a number of the questions about the answer to the ri…

**CoT false:**
> 1.5% of the two ways to 4.0.1.000/4.5 = 1/2.6.2. 100.1.000,200.000 m/s = 1.0.5.05 6.2.7.5.7.2.2.053.5.75 (4.6.2.5.5.1.6.023.14.17 5.9.4.1.3.4.8 = 1.5.5.5.6.3.1.6.5.4.7.0.8.5.6.8.5.…

---

#### Step 102000

**CoT true:**
> the answer for the correct answer the same idea of the correct answer 4. The answers. A student can be able to the correct answer. What is that the answer is the answer was the rig…

**CoT false:**
> 10 to 1. 15 feet 300.2. You can’t always be able to 4.5 inches. B) to 15 degrees F.3.5-4:15.5:12, 100.5.5.5.5/8 - 5.5.0.8.5. What happened to 3.4.3.8, you have a 1.25.8.80/100.11 3…

---


## arc_easy

**Steps:** 74000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 74000 | 41.60% | 92.2% | 0.64 | 0.71 | multiple_sentences(479), logical_connectors(416), self_questioning(267), reasoning_verbs(202) |
| 76000 | 45.20% | 97.4% | 0.73 | 0.75 | multiple_sentences(496), logical_connectors(470), self_questioning(299), step_indicators(234) |
| 78000 | 45.20% | 96.8% | 0.72 | 0.73 | multiple_sentences(493), logical_connectors(464), self_questioning(312), step_indicators(219) |
| 80000 | 41.00% | 97.0% | 0.72 | 0.74 | multiple_sentences(491), logical_connectors(458), self_questioning(318), step_indicators(226) |
| 82000 | 37.60% | 97.8% | 0.83 | 0.67 | multiple_sentences(495), logical_connectors(478), self_questioning(351), step_indicators(340) |
| 84000 | 24.00% | 64.8% | 0.43 | 0.41 | logical_connectors(498), reasoning_verbs(203), multiple_sentences(151), step_indicators(103) |
| 86000 | 27.40% | 98.2% | 0.91 | 0.49 | multiple_sentences(494), logical_connectors(475), self_questioning(464), reasoning_verbs(447) |
| 88000 | 27.20% | 99.0% | 0.90 | 0.51 | multiple_sentences(497), logical_connectors(476), self_questioning(470), reasoning_verbs(450) |
| 90000 | 29.60% | 97.4% | 0.85 | 0.52 | multiple_sentences(493), logical_connectors(467), self_questioning(424), reasoning_verbs(423) |
| 92000 | 28.60% | 98.8% | 0.87 | 0.53 | multiple_sentences(496), logical_connectors(472), self_questioning(435), reasoning_verbs(431) |
| 94000 | 28.20% | 99.0% | 0.86 | 0.53 | multiple_sentences(499), logical_connectors(451), self_questioning(433), reasoning_verbs(406) |
| 96000 | 28.00% | 98.4% | 0.84 | 0.53 | multiple_sentences(493), logical_connectors(444), self_questioning(426), reasoning_verbs(405) |
| 98000 | 27.40% | 99.2% | 0.83 | 0.52 | multiple_sentences(498), logical_connectors(441), self_questioning(435), reasoning_verbs(414) |
| 100000 | 28.00% | 100.0% | 0.91 | 0.53 | multiple_sentences(500), logical_connectors(478), self_questioning(468), reasoning_verbs(467) |
| 102000 | 28.40% | 100.0% | 0.89 | 0.52 | multiple_sentences(500), reasoning_verbs(472), self_questioning(472), logical_connectors(461) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 74000

**CoT true:**
> I have an opinion on the best way to feed the birds. Answer: This is not a complete explanation. I think I have an opinion on this. Answer: This is a more complete explanation. I a…

**CoT false:**
> The thin layer of rock on Earth's surface is the Cure of the thick layer of rocks on Earth Cure of the thin layer of rocks on Earth I selected: the thick layer on Earth I'm right t…

---

#### Step 76000

**CoT true:**
> chicken is more protein dense than pork, but if you cook it correctly, it will not be too hard for you. Question: Question: If the fat is more expensive, why would you want to eat …

**CoT false:**
> The number of birds that will ever eat fruit is greater than the number of bird species that will ever reproduce. Answer: The number of birds that will ever eat fruit is greater th…

---

#### Step 78000

**CoT true:**
> The number of birds that survive an extended period of time in the ocean is called the maximum number of individuals that can live on a single island. This is called the maximum nu…

**CoT false:**
> The white-tailed deer has lots of spots on its coat. The spots on its coat are covered with * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * …

---

#### Step 80000

**CoT true:**
> The number of offspring increase with level of pollution. Answer: The number of offspring increase with level of pollution.  Question: What are the 3 phases of the human developmen…

**CoT false:**
> chicken = 0.661 / 0.642 / 0.336 = 0.562 = 1.67%/ 0.881 = 2.25% This means: 1.67%/ 0.881 = 2.25% This means: 1.67%/ 0.881 = 3.14% This means: 1.67%/ 0.881 = 4.13% This means: 1.67%/…

---

#### Step 82000

**CoT true:**
> The size of the island refers only to the “founders” of the bird. The offspring are the other evolutionary offspring, and smaller offspring. You might be surprised to learn that: -…

**CoT false:**
> if the two are equally strong, then they will look very weak.  > > here > > > > models > classification > properties > > > models > class > classification method > > > models > cla…

---

#### Step 84000

**CoT true:**
> they'll new knowledge—... You are best answer key to beyer burn fewer you should be done away generally thought, because it'll have been helpful because they'll have been helpful b…

**CoT false:**
> because it doesn't). 2d ingredient of because it includes a lot of tells us literature pick of followed by and because it includes: all except for because you can you can you can y…

---

#### Step 86000

**CoT true:**
> What is true. The next day? First, but they have different ideas to the same method for your question, it. The question of the question 3. In the answer? In the most difficult ques…

**CoT false:**
> What is your questions.<|bos|>

---

#### Step 88000

**CoT true:**
> What is true. The answers in the time: What is the following points. - 2- The other words in the question, what the answer?<|bos|>

**CoT false:**
> What is important to do you need to compare the most common sense We know what they are looking to make sure you will be a mistake and what I am I need to do.<|bos|>

---

#### Step 90000

**CoT true:**
> What is because it's a problem? Should I know what you to write your question. For me a very important question and the answer is not the same thing in the most common to determine…

**CoT false:**
> The 150. The Great Black bear had a significant in the British explorer, but still the most important to 120. The scientists were more than 120 years ago, the U.S. 3. The populatio…

---

#### Step 92000

**CoT true:**
> What is correct answer to have learned by all probability of the most often referred to the other words. - The answer questions about the answer is not the first? What is the quest…

**CoT false:**
> The most effective way of the way they are less than 3. Which means that they are used for a good way, the same as well. For example, if you have a particular, we see that your own…

---

#### Step 94000

**CoT true:**
> The answer. The first c. Do you want to the hypothesis and The problem is in this question is to study of a model, and it was a few days and In the hypothesis about a problem is a …

**CoT false:**
> The answer The answer of the main piece of the is your hand, the back in this, and it is the right. If the most t the same time it is the middle of your way to the other hand the w…

---

#### Step 96000

**CoT true:**
> The answer The question the most powerful prediction error was the answer would be correct answer was one, the same as to a question, and the answer: The answer is the answer: Is i…

**CoT false:**
> What is going to be honest you to explain the process.<|bos|>

---

#### Step 98000

**CoT true:**
> The answer that the answer is true of the more than 3. Describe why the most important things you want to understand what is a series of a little girl in the questions about the fo…

**CoT false:**
> The answer this is a small objects (that means that you have questions. In the answer is to the answers to see, the answer is that you see you do not a question of the answer in th…

---

#### Step 100000

**CoT true:**
> The answer in the answer is to do you answer is the question? They do you think about this answer questions. I will be the answer to the right. We get to be more or two ways to be …

---

#### Step 102000

**CoT true:**
> What is When I don't they come to learn about the best time is a problem. I think I have an idea of a tree is the other information from the other. This is a great time, we have a …

---


## boolq

**Steps:** 66000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 66000 | 52.20% | 55.4% | 0.37 | 0.37 | multiple_sentences(376), logical_connectors(186), step_indicators(166), reasoning_verbs(109) |
| 68000 | 51.60% | 35.2% | 0.24 | 0.36 | multiple_sentences(304), logical_connectors(172), step_indicators(53), reasoning_verbs(36) |
| 70000 | 53.80% | 97.8% | 0.78 | 0.42 | multiple_sentences(493), logical_connectors(474), step_indicators(289), self_questioning(281) |
| 72000 | 60.20% | 90.2% | 0.62 | 0.47 | multiple_sentences(495), logical_connectors(401), reasoning_verbs(200), step_indicators(178) |
| 74000 | 61.60% | 91.6% | 0.64 | 0.47 | multiple_sentences(493), logical_connectors(427), reasoning_verbs(215), self_questioning(194) |
| 84000 | 50.60% | 78.0% | 0.51 | 0.25 | logical_connectors(472), step_indicators(244), reasoning_verbs(240), multiple_sentences(110) |
| 86000 | 37.40% | 92.0% | 0.75 | 0.35 | multiple_sentences(493), logical_connectors(422), step_indicators(404), reasoning_verbs(197) |
| 88000 | 37.20% | 88.8% | 0.72 | 0.36 | multiple_sentences(496), logical_connectors(403), step_indicators(361), reasoning_verbs(188) |
| 90000 | 39.00% | 92.4% | 0.70 | 0.37 | multiple_sentences(490), logical_connectors(438), step_indicators(337), reasoning_verbs(166) |
| 92000 | 38.00% | 93.4% | 0.71 | 0.36 | multiple_sentences(487), logical_connectors(417), step_indicators(342), reasoning_verbs(180) |
| 94000 | 40.00% | 91.8% | 0.73 | 0.36 | multiple_sentences(493), logical_connectors(429), step_indicators(343), reasoning_verbs(216) |
| 96000 | 38.40% | 94.0% | 0.73 | 0.37 | multiple_sentences(497), logical_connectors(433), step_indicators(340), reasoning_verbs(202) |
| 98000 | 38.80% | 91.8% | 0.72 | 0.37 | multiple_sentences(491), logical_connectors(420), step_indicators(334), reasoning_verbs(208) |
| 100000 | 45.60% | 96.6% | 0.79 | 0.38 | multiple_sentences(500), logical_connectors(466), step_indicators(374), reasoning_verbs(250) |
| 102000 | 48.60% | 98.2% | 0.81 | 0.38 | multiple_sentences(500), logical_connectors(467), step_indicators(380), reasoning_verbs(270) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 66000

**CoT true:**
> The answer to the first question in the response is no. I understand that this is the correct answer and I am using the correct word. But, there is a difference between the correct…

**CoT false:**
> The Olympic Games were not a "real" event. The events were events. The Games were the events that were actually occurring. The events were events. The events were not events. The e…

---

#### Step 68000

**CoT true:**
> the Olympic Games were a successful sport at the 1987 Winter Games, the first in 1980. The Games were a success because of a lack of pressure from the US and the US Congress. This …

**CoT false:**
> the 16th ball was scored by a 1-0 home.

---

#### Step 70000

**CoT true:**
> the 2011–2012 season was less than 3 months long (the 2009–2010 season was 3 months long). There are still 4 months left to go; and I still have to explain why the 2011–2012 season…

**CoT false:**
> the EU uses the word "exclusive" not "exclusive"; meaning only those members have the power to join the union. In other words: the EU does not have a legal basis for requiring a me…

---

#### Step 72000

**CoT true:**
> India has achieved the gold medal and the Olympics with the first gold medal in 1936, when a team of three men won a gold medal. The year 1936 is the year of India's national and i…

**CoT false:**
> the ball was a 1--1 tie in the National League between the Boston Braves and the Brooklyn Robins in 26 innings, at Braves Field in Boston on May 1, 1920, and Braves Field in Boston…

---

#### Step 74000

**CoT true:**
> the game was a 1--1 tie in the National League between the Boston Braves and the Brooklyn Robins in 26 innings, at Braves Field in Boston on May 1, 1920, and 24 games later that ye…

**CoT false:**
> The Arrowverse is an American media franchise and shared fictional universe that is centered on various TV series airing on The CW and web series airing on air series airing on air…

---

#### Step 84000

**CoT true:**
> 2009 alone,20095483 except for they'll new found out of and because of is one more than you cannotice of and because of with because of and because of and if you can you would have…

**CoT false:**
> for they'll have found out = No.<|bos|>

---

#### Step 86000

**CoT true:**
> 1997, the two days ago, so it is the best practice of the most important, and 1996 and the first time to 17. The last year, the U.S.<|bos|>

**CoT false:**
> 19750, 100 for the 8, they started on the "All I have a 3: 1. 1 to be a little more than 150-6:12. 3 m, 2. 2005. 1. 5 150. 250.1.0.4x and 400 people.4-14,000.5-244-inch gap in the …

---

#### Step 88000

**CoT true:**
> 2016, the 18823 days of the 16000, but on the world is a few days of 1911. I made the 1989 16,000 people of 19452 years ago. The 1994, 1971, it was only 1961, 1970,000 men died and…

**CoT false:**
> 1965, and 3. Banks, 2 feet for this was in 6:45,000. The 18792: 200, 150. 1/16. 1895. The second (1915th century, 9.2, the 5. 3.2 173. It was 25, 3rd.6,000. 5.2 miles of 12; 6, 340…

---

#### Step 90000

**CoT true:**
> 1967, and 2014 to 4, the new 1, but all those were all the last half of 7. 7 miles a day. The same length of 7:12. The next in his 100. The rest of the 14, a few minutes,000. The s…

**CoT false:**
> The 6, 8-3, and the famous by B. The history of the most important to make up to be a broad, and H. The 19885, 8th century, and his most likely to 1986, 1977, 1997 3, and the 1930.…

---

#### Step 92000

**CoT true:**
> 1942. 7 12 p. The 3 times during 1984.1:000 miles. The first successful,000 were 8. 127.1.5 m (375) to 2.5.1.5. In 5 11.8.5.8.6.6.106.5. A total 4 0.7.5.5.257. The "T. 500.6: 126. …

**CoT false:**
> The 4. 1500 B Croun.)<|bos|>

---

#### Step 94000

**CoT true:**
> 000-13. A good reason for the 7:3.7. In 5,000 to 1, 8, 13 200.2, 5 miles, a total of the course in the other 1.1.5. It was no one year, 2.6.1.3.4 to 500,7, the most popular belief …

**CoT false:**
> 19. The U.S.<|bos|>

---

#### Step 96000

**CoT true:**
> 1945, the United States have no rules that the Olympic games for this year. The sport and 1999, 2003- 1982, 1962, the 2002-08, 1995 to 1995, 20000, 1971 In 1977, 1992, the 1993 in …

**CoT false:**
> 000 pounds. 5 miles. 8-inch) to the way to make a.m. In addition, 1897. 7: 2014, 6,000.3.5. The 3 times in the "The 12 inches (800) 6, but the 2.7.3.6.1% of the 3 times a week was …

---

#### Step 98000

**CoT true:**
> 000 in the first, a little time on the first day's three months, but because he would have been 17, 7: 5 madd the 12 weeks to 5 hours of the 16. But there was the 1. This was 9 day…

**CoT false:**
> "The answer to 6 votes on Oct. 14, you had no one year, in a Republican Party and 2012, 1970 This is the Constitution to 1965, the election, 1) " (2, 11, 1911, 3.6, 20, 120.7, 15- …

---

#### Step 100000

**CoT true:**
> 000. The 125 miles west were all the first part of the 3.00: 1/000,000,000. They were 8 inches (111/11:000/120 miles (120,000. In the average.250 m) 1.8/100 to 8.000) • A good news…

**CoT false:**
> The U.S. (in other U.S. If you have already signed, the United States and 2011) There are the U.S. United States, in the United States The United States. This is a member of Repres…

---

#### Step 102000

**CoT true:**
> 000 points. 12/6 times over the first 16" for the "t, and the 4th of 1854. They saw the second. The same pattern of 12.1/15 minutes was about 100. The problem was 169. In 150. The …

**CoT false:**
> 19800, 2005, 1989.8.0.0. In addition to 3. 2003, the United States, 1995, the 2008. 3. 1.2. 1999, the 19614.3.9.7.1.7.0.0. In 1985.500.5% of 1.000.7 percent of 19657.02 400.000.000…

---


## commonsense_qa

**Steps:** 66000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 66000 | 24.80% | 59.4% | 0.33 | 0.39 | multiple_sentences(423), logical_connectors(236), reasoning_verbs(103), self_questioning(60) |
| 68000 | 24.20% | 11.6% | 0.07 | 0.25 | multiple_sentences(103), logical_connectors(56), step_indicators(11), self_questioning(11) |
| 70000 | 24.80% | 96.0% | 0.75 | 0.38 | multiple_sentences(495), logical_connectors(453), self_questioning(322), step_indicators(263) |
| 72000 | 26.00% | 88.0% | 0.63 | 0.35 | multiple_sentences(487), logical_connectors(364), self_questioning(297), reasoning_verbs(227) |
| 74000 | 27.00% | 91.8% | 0.67 | 0.36 | multiple_sentences(489), logical_connectors(382), self_questioning(347), reasoning_verbs(258) |
| 84000 | 17.00% | 66.0% | 0.45 | 0.34 | logical_connectors(471), multiple_sentences(204), step_indicators(168), reasoning_verbs(134) |
| 86000 | 17.00% | 98.6% | 0.93 | 0.38 | multiple_sentences(493), logical_connectors(485), self_questioning(484), reasoning_verbs(466) |
| 88000 | 17.00% | 99.0% | 0.93 | 0.38 | multiple_sentences(496), logical_connectors(486), self_questioning(486), reasoning_verbs(477) |
| 90000 | 17.00% | 99.2% | 0.89 | 0.39 | multiple_sentences(496), logical_connectors(479), self_questioning(443), reasoning_verbs(439) |
| 92000 | 17.00% | 98.2% | 0.87 | 0.38 | multiple_sentences(493), logical_connectors(468), reasoning_verbs(436), self_questioning(427) |
| 94000 | 17.00% | 98.0% | 0.87 | 0.39 | multiple_sentences(494), logical_connectors(467), reasoning_verbs(437), self_questioning(412) |
| 96000 | 17.00% | 97.0% | 0.83 | 0.39 | multiple_sentences(495), logical_connectors(443), reasoning_verbs(407), self_questioning(403) |
| 98000 | 17.00% | 97.4% | 0.83 | 0.38 | multiple_sentences(493), logical_connectors(435), self_questioning(425), reasoning_verbs(422) |
| 100000 | 17.00% | 100.0% | 0.92 | 0.39 | multiple_sentences(500), logical_connectors(489), reasoning_verbs(481), self_questioning(454) |
| 102000 | 17.00% | 100.0% | 0.91 | 0.39 | multiple_sentences(500), logical_connectors(484), reasoning_verbs(483), self_questioning(456) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 66000

**CoT true:**
> I have not been taught to write because I haven't learned to read. How can I teach that? Do I need to learn how to write? Why do I need to learn how to write? Or how do I teach it?…

**CoT false:**
> I have not been taught to write by chance. I am not aware of anyone who could write or write using a pen, but I am not sure. Could you please explain?

---

#### Step 68000

**CoT true:**
> B is the first thing you say (from the first sentence) about the moon. If you were in a position of power, what would you do? For example, if you were in a position of wealth, what…

**CoT false:**
> D

---

#### Step 70000

**CoT true:**
> B is a B is a It is a We can think of a number like B, but a number is not a number. For example, I could solve 1000 equations (1+10000+2) by solving B=10000 B=10000 B=10000=10000 …

**CoT false:**
> D is the most important number in the data set. I had to guess the least important number before I could answer the question. I got 12.  2014 was the warmest year in the 500-year r…

---

#### Step 72000

**CoT true:**
> D If you are asking about whether you must eat a certain amount of a certain amount of food in a certain location, you can use the word "shift" to indicate that you are making a ch…

**CoT false:**
> D In the first experiment, I (1) gave her a (2) an experiment on the use of a. a bird feeding on a (3) a bird feeding on the (4) a pet bird feeding on a (5) a pet bird feeding on a…

---

#### Step 74000

**CoT true:**
> D In the past, it was expected that someone would be making a mistake. I tried to avoid it, as I was a little bit more open-minded. I would have tried to avoid the fact that there …

**CoT false:**
> B is a good candidate to pick: B is a good candidate to choose: C is a good candidate to pick: D is a good candidate to choose: A is a good candidate is a good candidate to choose:…

---

#### Step 84000

**CoT true:**
> they'll new knowledge of three tiny if you can you can you can you must not only if you're too much greater because it's for they're who are best if you can you can you have been c…

**CoT false:**
> they'll link<|bos|>

---

#### Step 86000

**CoT true:**
> What is correct answer the other, a particular you think of the test this case, we have the question of the questions about the answer is not the same type of the answer is wrong? …

**CoT false:**
> What is correct answer the following 4.<|bos|>

---

#### Step 88000

**CoT true:**
> What is your answer the same 4. So, 4. Find it is the rest of your question is to see the answer is the answer for your answer You are we use the same question. Do you are not alwa…

**CoT false:**
> What is in the question to find information does one of the correct sentence above. - A 5) 1)<|bos|>

---

#### Step 90000

**CoT true:**
> What is that you have a little of the main question and 5. I have in an object and the most people are a child's the correct for the answers b. Do you do they will make sure that i…

**CoT false:**
> What is your question b/12.<|bos|>

---

#### Step 92000

**CoT true:**
> What is in the (2015). There are you are people find yourself 1. 3. What did you are the same thing you get to c. You think and you do you can get the two is, you can you are all o…

**CoT false:**
> What is wrong The 10.<|bos|>

---

#### Step 94000

**CoT true:**
> I have your answer the same 2. Did you will be told you think about what you do I think about is the 4. I would like to tell you have no answer is that they will the truth (200% of…

**CoT false:**
> The answer in the 11 - 40 cm 11: This is 1/21, and 1) Is the 6. The two pieces of the 4.4. (16: a 11 B, 3. 12 2. 17 (4) 11 and 11 - 5.00 BC (17 3.6) 5 3 3. 3.8. 13 c.8.25 42 5.9.4.…

---

#### Step 96000

**CoT true:**
> What is to talk to the answers you go away from the " in his or she sees I want to know the I know how you get the question to ask the way that you want to get in the answer, your …

**CoT false:**
> What is in the answer is that I’ve talked about the most commonly used by the problem is in your questions about your answers to the way to the questions about the other words that…

---

#### Step 98000

**CoT true:**
> What is in the b) Why is missing one of the difference between 1. For this question about the right, you have a teacher 2. Why does not the two or a little and you get the answer, …

**CoT false:**
> What is in the most likely to answer one of the moon you say "I know what to find a to the most important part of the sky, how to know it's a small number is your the tree at the m…

---

#### Step 100000

**CoT true:**
> What is wrong a simple questions in writing? - How can talk about I don't What are you want to be how to do you've got into the problem and not a mistake in your child's a good gra…

---

#### Step 102000

**CoT true:**
> What is wrong the wrong answer is often misunderstood by the question (it’s a that was wrong. I was, and for a problem of tells the problem: Do you do you can we have a good studen…

---


## copa

**Steps:** 38000 → 42000  (3 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 38000 | 56.00% | 0.0% | 0.00 | 0.00 |  |
| 40000 | 59.00% | 0.0% | 0.00 | 0.00 |  |
| 42000 | 57.00% | 0.0% | 0.00 | 0.00 |  |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 38000

**CoT false:**
> 

---

#### Step 40000

**CoT false:**
> The United States is not a sovereign nation, but a sovereign state. For instance, I think that a federal government that is not sovereign is not an independent government. Therefor…

---

#### Step 42000

**CoT false:**
> The government in the country is very violent, and the people in the country are very corrupt. My analysis is that

---


## hellaswag

**Steps:** 66000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 66000 | 29.20% | 49.4% | 0.28 | 0.44 | multiple_sentences(374), logical_connectors(184), reasoning_verbs(91), self_questioning(56) |
| 68000 | 29.80% | 47.2% | 0.30 | 0.49 | multiple_sentences(351), logical_connectors(168), step_indicators(116), reasoning_verbs(68) |
| 70000 | 30.40% | 99.2% | 0.82 | 0.65 | multiple_sentences(499), logical_connectors(485), reasoning_verbs(324), step_indicators(321) |
| 72000 | 29.40% | 96.4% | 0.76 | 0.66 | multiple_sentences(500), logical_connectors(447), step_indicators(327), reasoning_verbs(257) |
| 74000 | 30.80% | 96.0% | 0.71 | 0.68 | multiple_sentences(494), logical_connectors(442), reasoning_verbs(256), step_indicators(246) |
| 84000 | 25.20% | 69.6% | 0.46 | 0.52 | logical_connectors(500), reasoning_verbs(218), step_indicators(149), multiple_sentences(136) |
| 86000 | 24.20% | 96.6% | 0.85 | 0.73 | multiple_sentences(494), logical_connectors(475), step_indicators(408), reasoning_verbs(301) |
| 88000 | 24.40% | 96.0% | 0.82 | 0.72 | multiple_sentences(489), logical_connectors(462), step_indicators(378), reasoning_verbs(314) |
| 90000 | 24.40% | 93.8% | 0.73 | 0.71 | multiple_sentences(487), logical_connectors(448), step_indicators(311), reasoning_verbs(234) |
| 92000 | 24.20% | 94.0% | 0.75 | 0.71 | multiple_sentences(489), logical_connectors(439), step_indicators(334), reasoning_verbs(255) |
| 94000 | 26.00% | 95.6% | 0.80 | 0.72 | multiple_sentences(491), logical_connectors(449), step_indicators(362), reasoning_verbs(311) |
| 96000 | 25.40% | 95.0% | 0.76 | 0.71 | multiple_sentences(494), logical_connectors(443), step_indicators(332), reasoning_verbs(263) |
| 98000 | 25.20% | 94.2% | 0.75 | 0.72 | multiple_sentences(489), logical_connectors(441), step_indicators(314), reasoning_verbs(262) |
| 100000 | 25.00% | 99.6% | 0.89 | 0.76 | multiple_sentences(500), logical_connectors(488), step_indicators(412), reasoning_verbs(395) |
| 102000 | 25.20% | 99.4% | 0.90 | 0.76 | multiple_sentences(500), logical_connectors(492), step_indicators(418), reasoning_verbs(381) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 66000

**CoT true:**
> I am the only one who has read the passage and I can reason a way out. I don't have the background to know what to do with the ideas I'm writing.

**CoT false:**
> I am able to use the same syntax to produce the same output; it works for all levels of analysis.

---

#### Step 68000

**CoT true:**
> The colour I chose to wear has a history of being used to bring good luck. It is said that I have always been a good person, but I only now used it to refer to myself.

**CoT false:**
> The most important thing you can do is never say no. If you choose to say no, your life will be completely different. You will not have the courage to express your feelings about t…

---

#### Step 70000

**CoT true:**
> The colour red is not always good for your health. For example, red wine is toxic to cats, so it's best to avoid it. Red wine contains a lot of antioxidants, so it might be benefic…

**CoT false:**
> The woman walks faster when she's running. The woman runs more when she's running at a slightly greater speed and, if she's running, she can run faster too. The woman runs faster w…

---

#### Step 72000

**CoT true:**
> The more times you use your mobile phone, the more likely you are to lose your sleep. And, yes, sleep loss is not a problem if you don't use your mobile phone too often. But it's a…

**CoT false:**
> I have had a lot of difficulty with two of the key words here: self and others. If I want to write a sentence, I can't do this. I am not sure how to write a better sentence. I can'…

---

#### Step 74000

**CoT true:**
> The most important thing is to avoid people who are very comfortable with using an expensive colour for their personal hygiene. I decided to use the colour blue to cover up the app…

**CoT false:**
> I have two different types of hair on my face. I have gray hair (or white hair) that I have dark hair. My hair is black in color. I have black hair (or black hair color) that I hav…

---

#### Step 84000

**CoT true:**
> they'll new knowledge; they'll new knowledge of because they'll new knowledge of because they'll new this is best if you can you can you'll new, because it has been used to be late…

**CoT false:**
> if you’re because it would you'll bey good news spread the best in order of because it includes a lot of because you'll new, because it includes a lot of because you'll new for you…

---

#### Step 86000

**CoT true:**
> the correct for the right: A small objects for the "What a "B) to draw it. What is an item is the main concern is very dangerous in the problem, they want to find some things and y…

**CoT false:**
> What is what you can tell if you as to use this information can lead us to help you may have to the questions. - How to look for an interview with the right. When you are they want…

---

#### Step 88000

**CoT true:**
> What is, and the word you're speaking or something, you see my favorite part of the things, you are all about the most of the way they could be easy to do is going to think. You co…

**CoT false:**
> Make sure to the most dangerous. 6. These are to your nose to do not the symptoms can you may be very useful for the top of your neck.<|bos|>

---

#### Step 90000

**CoT true:**
> Do not just a good. 3. To build your hands A child can be sure you get your neck, but also be able to relax, as well.<|bos|>

**CoT false:**
> When you want to the most of the questions you are most cases when you need to the only the best, you need to be a candidate’s doctor’s name, ask for your doctor to help, it’s life…

---

#### Step 92000

**CoT true:**
> you are more than you don't use what you're the right place where it's important to think you want to see your eyes and you have to use your eyes for your eyes that you are the eye…

**CoT false:**
> Choose a bit of your new or her in the right spot, too much to make it's the top. If you will be able to be able to handle the other way to the tree.<|bos|>

---

#### Step 94000

**CoT true:**
> You can’t have to have some cases there are all the right place of things that they are more. 5. This is a little things to do something different, in the most effective if you wan…

**CoT false:**
> <|bos|>

---

#### Step 96000

**CoT true:**
> if you need to do I'm looking for things in your head on the correct. I tell them. 3. It's a lot of the same way you need to see how to help you do I'm very well. It sounds a lot o…

**CoT false:**
> <|bos|>

---

#### Step 98000

**CoT true:**
> They are too much. When it to say. 5. If you to see the wrong. I will find the correct. You are important to do is easy to have a little about this is that there's also a lot of Th…

**CoT false:**
> <|bos|>

---

#### Step 100000

**CoT true:**
> You can’t have to know it will happen after you. The last month? You should be in a lot of all the same thing is not a way. Do you don't you see the other than 15 minutes. The tric…

**CoT false:**
> 1/2 cup of about 1990 cm) 3x a bit of paper, but the table.6. 2.3/5/2.4. The 1. The same length of 4 times per square foot of 1.5.5.5cm 200.5.5. 3.3.8.5.4.8.8: 4/2.4.2x 5. The diff…

---

#### Step 102000

**CoT true:**
> You can’t have to learn. Your child gets you to make a You should be careful with a good, or a little bit of your hand and you think about your friend or a bit in a picture. You ha…

**CoT false:**
> 1/2 cup of coffee. Tall the dish.4. (1. 4: 1: 1. 3/125.6. 12/2 cups 3 - 1 405.6.5.1.5.2.1/8. 1.5.1.2.8-7.5.3.3.3.3.5.1.2 cups of the original design:4.2.3.5.1.2.3.5.5.6.2.5.5.5.4.6…

---


## hellaswag_zeroshot

**Steps:** 38000 → 42000  (3 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 38000 | 30.40% | 0.0% | 0.00 | 0.00 |  |
| 40000 | 30.40% | 0.0% | 0.00 | 0.00 |  |
| 42000 | 30.40% | 0.0% | 0.00 | 0.00 |  |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 38000

**CoT false:**
> 

---

#### Step 40000

**CoT false:**
> The colour of your hair is always more delicate than the colour of your skin. The color of your skin is always more delicate than that of your hair. But the colour of your skin is …

---

#### Step 42000

**CoT false:**
> The colour of your hair is important. White is the colour of white hair. White hair is considered the best colour. White hair is considered the worst colour. White hair is consider…

---


## openbook_qa

**Steps:** 66000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 66000 | 28.60% | 49.6% | 0.31 | 0.45 | multiple_sentences(382), logical_connectors(196), reasoning_verbs(112), step_indicators(47) |
| 68000 | 28.80% | 13.6% | 0.11 | 0.46 | multiple_sentences(108), logical_connectors(104), step_indicators(26), reasoning_verbs(14) |
| 70000 | 29.20% | 98.2% | 0.77 | 0.68 | multiple_sentences(496), logical_connectors(479), self_questioning(303), step_indicators(278) |
| 72000 | 28.60% | 89.0% | 0.64 | 0.69 | multiple_sentences(471), logical_connectors(411), reasoning_verbs(234), self_questioning(230) |
| 74000 | 29.80% | 91.6% | 0.66 | 0.72 | multiple_sentences(476), logical_connectors(418), self_questioning(280), reasoning_verbs(247) |
| 84000 | 22.20% | 64.4% | 0.42 | 0.43 | logical_connectors(494), multiple_sentences(182), reasoning_verbs(178), step_indicators(80) |
| 86000 | 24.60% | 99.0% | 0.93 | 0.49 | multiple_sentences(497), logical_connectors(480), self_questioning(478), reasoning_verbs(467) |
| 88000 | 24.60% | 98.8% | 0.90 | 0.49 | multiple_sentences(497), logical_connectors(475), self_questioning(475), reasoning_verbs(469) |
| 90000 | 23.40% | 99.2% | 0.89 | 0.50 | multiple_sentences(495), logical_connectors(478), reasoning_verbs(456), self_questioning(430) |
| 92000 | 24.20% | 98.6% | 0.87 | 0.50 | multiple_sentences(496), logical_connectors(469), reasoning_verbs(467), self_questioning(432) |
| 94000 | 22.60% | 99.4% | 0.90 | 0.51 | multiple_sentences(499), logical_connectors(474), reasoning_verbs(454), self_questioning(435) |
| 96000 | 23.60% | 98.4% | 0.86 | 0.49 | multiple_sentences(495), logical_connectors(453), reasoning_verbs(449), self_questioning(436) |
| 98000 | 24.00% | 97.6% | 0.84 | 0.50 | multiple_sentences(493), reasoning_verbs(441), logical_connectors(431), self_questioning(430) |
| 100000 | 22.80% | 100.0% | 0.94 | 0.52 | multiple_sentences(500), reasoning_verbs(492), logical_connectors(487), self_questioning(470) |
| 102000 | 23.00% | 100.0% | 0.93 | 0.51 | multiple_sentences(500), reasoning_verbs(491), logical_connectors(480), self_questioning(470) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 66000

**CoT true:**
> I'm in the process of developing a series of exercises to help me write down my ideas. What's the point if I'm just trying to explain some concepts to someone who doesn't have a ba…

**CoT false:**
> The best way to explain that is to say that the mass of the earth is 7.2 × 1011 kg. The mass of the earth is 7.2 × 1011 kg.

---

#### Step 68000

**CoT true:**
> The muscles contract to move the bone out of the way in order to accommodate for the increased force the muscles receive. So when I put the arms back in the air, the muscles get to…

**CoT false:**
> mosquitoes are dangerous

---

#### Step 70000

**CoT true:**
> mosquitoes are the most common type of mosquito in the world. The idea: mosquitoes are good at flying. My idea: mosquitoes are the most common mosquito in the world. The idea: mosq…

**CoT false:**
> The man's heart stopped just before he touched the ice cube, causing the front of the car to slow down. (If you don't know what "cord" is, try: "Cord" is the English word for 'cord…

---

#### Step 72000

**CoT true:**
> mosquitoes are more likely than us to know and answer questions about weather. Do you know that mosquitoes don't like to get into the sun? Yes. And some mosquitoes don't like to ge…

**CoT false:**
> The human will throw the spear and the animal will throw the spear. Is that a right or wrong?<|bos|>

---

#### Step 74000

**CoT true:**
> mosquitoes are the most dangerous species. A: a lot of people, right? A: people can't control mosquitoes. That's why they're called mosquitoes. A: mosquitoes are big. A: you have t…

**CoT false:**
> crop watering I selected: crop watering  I chose: crop watering I chose: crop watering I chose: crop watering I selected: crop watering I chose: crop watering I chosen: crop wateri…

---

#### Step 84000

**CoT true:**
> they'll new knowledge of containing too much if you can you'll have been shown that because it includes:... -1483 why they'll new this is one more because it'll new this is given t…

**CoT false:**
> they'll have been helpful because they'll new knowledge of three factors of because it'll have been told that you can you can you'll have been helpful because they'll have been con…

---

#### Step 86000

**CoT true:**
> What is your questions. Why does my heart? What is the facts of this is it is important for yourself. How does the problem with a good news you should you are the answers on the co…

**CoT false:**
> What is important to the difference between the concepts in the material and correct order to help you are all your argument, I can you can you have to think that you want to write…

---

#### Step 88000

**CoT true:**
> What is going to do you think is trying to find out how did you think about it is an idea? What do you are the questions and what we have a simple answer. Why would you do not the …

**CoT false:**
> What is your answer to answer, 22 and I read it may be sure to know that they will you are trying to be able to avoid this way, and not only the way. - Do you have them.<|bos|>

---

#### Step 90000

**CoT true:**
> What is going to be very helpful "Let's what is good place for the answer is an idea? - You will be able to determine what you go to help you can find information is an easy for th…

**CoT false:**
> What is good to be good way to try to use a great job done by the most important, but that you need to get to use it.<|bos|>

---

#### Step 92000

**CoT true:**
> What is important to do you will need to read more than what’s possible? What are bad for your problem is not you are the answers to be afraid of the other people are many times. H…

**CoT false:**
> What is your answer to make you should answer all the correct answers from the right answer questions.<|bos|>

---

#### Step 94000

**CoT true:**
> What is going to do you will need to hear. It is because you know what they are looking to understand the right. You are working with your job for your eyes on the answers from the…

**CoT false:**
> What is important to be useful.<|bos|>

---

#### Step 96000

**CoT true:**
> What is going to be good question? Should I want to think Brush your own beliefs? - How do the problem is the best way of the difference between the best way to answer is wrong ans…

**CoT false:**
> What is 1)<|bos|>

---

#### Step 98000

**CoT true:**
> What is going to be good and a solution that you will be interested in my students who are looking to make a little to do not trying to be honest. We get to get started at the most…

**CoT false:**
> What is important to understand the way to communicate using the information and explain the problem is that you want to make a new ideas and what you have a specific skills in the…

---

#### Step 100000

**CoT true:**
> What is, you have questions that, there are doing is the "Is your answer the end. I do you're doing it's a problem is wrong, and is a big enough to make them, not the answer is no,…

---

#### Step 102000

**CoT true:**
> What is, you have learned from my practice tests that you have got off. You need to make your first step to know what to think that the do not thinking about what you should be goo…

---


## piqa

**Steps:** 74000 → 102000  (15 runs)

| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Top indicators |
|------|----------|-------|--------------|---------------|----------------|
| 74000 | 59.80% | 94.6% | 0.70 | 0.65 | multiple_sentences(490), logical_connectors(423), step_indicators(246), reasoning_verbs(240) |
| 76000 | 61.00% | 97.8% | 0.79 | 0.65 | multiple_sentences(496), logical_connectors(462), step_indicators(324), self_questioning(295) |
| 78000 | 60.60% | 97.8% | 0.77 | 0.67 | multiple_sentences(497), logical_connectors(468), self_questioning(314), step_indicators(303) |
| 80000 | 57.60% | 96.6% | 0.77 | 0.70 | multiple_sentences(496), logical_connectors(448), step_indicators(321), self_questioning(275) |
| 82000 | 57.00% | 97.4% | 0.85 | 0.66 | multiple_sentences(495), logical_connectors(471), step_indicators(374), self_questioning(338) |
| 84000 | 50.00% | 63.4% | 0.43 | 0.50 | logical_connectors(492), multiple_sentences(176), reasoning_verbs(169), step_indicators(108) |
| 86000 | 51.20% | 97.2% | 0.89 | 0.61 | multiple_sentences(490), logical_connectors(464), self_questioning(446), reasoning_verbs(411) |
| 88000 | 52.40% | 96.8% | 0.87 | 0.62 | multiple_sentences(491), logical_connectors(460), self_questioning(445), reasoning_verbs(428) |
| 90000 | 51.80% | 97.2% | 0.83 | 0.61 | multiple_sentences(491), logical_connectors(450), reasoning_verbs(381), self_questioning(376) |
| 92000 | 51.60% | 98.2% | 0.85 | 0.61 | multiple_sentences(494), logical_connectors(441), reasoning_verbs(412), self_questioning(406) |
| 94000 | 52.60% | 96.8% | 0.84 | 0.63 | multiple_sentences(498), logical_connectors(443), reasoning_verbs(390), self_questioning(348) |
| 96000 | 51.60% | 97.0% | 0.83 | 0.62 | multiple_sentences(497), logical_connectors(430), reasoning_verbs(395), self_questioning(370) |
| 98000 | 52.60% | 96.2% | 0.80 | 0.62 | multiple_sentences(495), logical_connectors(418), reasoning_verbs(378), self_questioning(366) |
| 100000 | 52.80% | 99.6% | 0.92 | 0.66 | multiple_sentences(500), logical_connectors(478), reasoning_verbs(459), self_questioning(434) |
| 102000 | 51.40% | 99.0% | 0.91 | 0.65 | multiple_sentences(500), logical_connectors(474), reasoning_verbs(460), self_questioning(435) |

### Reasoning samples (one CoT true, one CoT false per step)

#### Step 74000

**CoT true:**
> I have two different ways of measuring the carbon content of foods. I first want to measure the carbon content of the products and then I want to know the total carbon content of t…

**CoT false:**
> To shape a steel buckle, you have to pull it apart to desired shape. I picked: To shape a steel hinge, you have to pull it apart to desired shape. I chose: To shape a hinge, you ha…

---

#### Step 76000

**CoT true:**
> The best way to make butter is to take a butter recipe and get it in the middle of the butter cooking process. If you don’t want the butter to be done in the middle of the butter c…

**CoT false:**
> The sun can be seen with one eye, but if it were blocked, you would see a star, as if the earth were in the middle. If I were to look at the sun, it would appear to be a little bla…

---

#### Step 78000

**CoT true:**
> The best way to get the fat out of your food is to roast it with a meat thermometer. The fat is in the fat and the heat it produces when it is cooked is what makes the meat good at…

**CoT false:**
> I'm thinking about how to bake a pan with a bit of extra sauce, and how to mix a couple of cloves.  |Home | Articles | Products | Product News What You'll Learn What You'll Learn -…

---

#### Step 80000

**CoT true:**
> If you think that the fat that you chop down is the only ingredient you can use to make the fat-free butter, turn it into butter by heating the fat in a butter or fat-to-fat conver…

**CoT false:**
> To shape the strap or pin and not the brace.  Question: To create a curve in the bottom of the strap or pin and not the brace.  (To: K-12) The 4th grade science standard includes 4…

---

#### Step 82000

**CoT true:**
> If you are a fan of crunching numbers, then you are into calculations. Most people knows that 1 pound is equal to a one-hour work shift. This also applies to the final answer for t…

**CoT false:**
> if you are not at all aware of how you are using the pot, how can you prevent the transfer of volatile substances from the pot to the glass? If you are03)<|bos|>

---

#### Step 84000

**CoT true:**
> they'll new, they'll have been helpful because they'll have been used to be used for they're new, because you'll have been used to be taught us future becomes part 2000 and if you …

**CoT false:**
> they'll new knowledge of because they'll new knowledge of because they'll new spread the best answer key words becomes if you can you'll new knowledge of because you can you can yo…

---

#### Step 86000

**CoT true:**
> 1. The answer this problem that? Yes, and 19938. This is about how much of a few minutes. There are not, the food items that the top of the 7, a lot of your problem solving, the mi…

**CoT false:**
> What is correct answer the difference. 26<|bos|>

---

#### Step 88000

**CoT true:**
> 1. The answer this will be asked to a sample to keep track, and you might need to do not only the correct. The biggest problems are usually takes you can be 0. For example. They ar…

**CoT false:**
> What is in the answer this, if you see a mistake.<|bos|>

---

#### Step 90000

**CoT true:**
> 1. The more than you may include something. (the average? 2. You can make it. 3 times the same time to 100 grams of the table. -5. Use a day (or 3 cup is 2.5.8.5. Make sure there i…

**CoT false:**
> What is wrong. The information.<|bos|>

---

#### Step 92000

**CoT true:**
> 1. The answer questions to see two pounds of the box so that your food is, then put together. Then, and then you have to see if you're ready for the left to do that it and the bag.…

**CoT false:**
> <|bos|>

---

#### Step 94000

**CoT true:**
> 1 pound of 8" the product: 7. They are in the bottom of sugar. 8. This is 100 calories, then added to 5. This is 6.8" (6 inches wide at 100.5 times more than 250 to 300.5.5.7.7.9/5…

**CoT false:**
> 1 cup of 15 to ½ 7.5% Note: 4.8 oz. 3 times as 2.5: 3. The 3.7.7.6/4.3.7.6.5.2.5.7.2.3.9.5.9.4.4.8.5.4.3.3.6.6.5.5.8.6.6.2.2.4.5.1.9.4.5.5.3.8.5.5.5.6.6.2.3.5.2.7.9.2.5.3.2.5.1.4.3…

---

#### Step 96000

**CoT true:**
> 1 gallon of 15 pounds in that gets 8 inches away from the end of 6 pounds. The first is 100 pounds.3 liters of 4 ounces per day.6 lbs, a day. 16 to 2.5 pounds of 1. This is needed.…

**CoT false:**
> What is an answer the information 1.<|bos|>

---

#### Step 98000

**CoT true:**
> 1 pound of 8- If you to 50% of three days. 1000 calories from 4 times more than 2, or 15 times.5 minutes of 6% more than 1,20000 calories per day. The average of 0 calories to 8.0 …

**CoT false:**
> What is important to be I’m probably more about the question or if your answer, and I'm not just know what is a lot of the number of the answer. This is a simple: How are the answe…

---

#### Step 100000

**CoT true:**
> What is going to do you want to put down have to say we know what I find it's the problem. The answer to answer. What would like to see if you're the answer in the question? What i…

**CoT false:**
> 1/2/12: the bottle with a problem with sugar is ready to the recipe is ready for the same amount of 6. You must be enough to 2. What is to a week (1/3" or 100.4 cups of 1/2½ inches…

---

#### Step 102000

**CoT true:**
> What is, you have a little different in the first answer to read: You can do you need to understand the answers. You are trying to know. Let's wrong? Do you should you need to be t…

**CoT false:**
> 1 pound of 15. Now place by 4.8. Use a little piece of water 1/8. 6. 15.1.5. If you have 8:3.5. Cut back to 1.5.5.5.5, and 1.5.5.4.1.1.7.5.8.8.6.8.5.4.4 pounds of 1. 6.1.8.5.2.1.8.…

---



## Pattern notes

- **84k:** Treat as outlier; CoT % and coherence dip across benchmarks, then recover by 86k.
- **Indicators:** `multiple_sentences` and `logical_connectors` dominate when not at 84k; at 84k, indicator mix often shifts.
- **Samples:** Compare 82k vs 84k vs 86k text to see the coherence/quality dip at 84k.
