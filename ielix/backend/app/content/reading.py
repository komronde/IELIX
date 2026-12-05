"""Reading test bank. Answers never leave the server until a test has been submitted."""

READING_TESTS: list[dict] = [
    {
        "id": "read-rivers",
        "title": "The Quiet Revival of Urban Rivers",
        "level": "Band 5.5-6.5",
        "minutes": 12,
        "passage": [
            "For most of the twentieth century, rivers that ran through major cities were treated as little more than drains. Factories discharged waste directly into the water, and sewage systems often overflowed after heavy rain. By the 1960s, several European rivers had been declared biologically dead, containing almost no fish and very little oxygen.",
            "The turnaround began when governments introduced strict limits on industrial discharge and invested in modern wastewater treatment. In London, the Thames showed some of the clearest results. Surveys in the 1950s found no fish in the central stretch of the river, yet by 2020 more than 115 species had been recorded, including seahorses and eels. Scientists attribute this recovery largely to improved oxygen levels rather than to any deliberate restocking programme.",
            "Recovery has not been uniform, however. Microplastics and chemicals from agriculture continue to enter many waterways, and ageing drains still release untreated sewage during storms. A project in Copenhagen has taken a different approach: the city opened public swimming areas along its harbour in 2002, which encouraged residents to take an interest in water quality and to demand further improvements.",
            "Critics argue that celebrating these successes may create complacency. Dr Helen Marsh, an environmental engineer, warns that clean-looking water can still contain harmful bacteria, and that climate change is likely to bring heavier rainfall, putting further pressure on old infrastructure. She believes that cities should combine new treatment technology with green spaces, such as wetlands, that absorb stormwater before it reaches the river.",
        ],
        "instructions": "Choose TRUE, FALSE or NOT GIVEN for questions 1-4, choose the correct letter for questions 5-6, and write ONE WORD ONLY for questions 7-8.",
        "questions": [
            {"id": "q1", "type": "tfng", "text": "By the 1960s, some European rivers contained almost no fish.", "answer": "TRUE", "explanation": "Paragraph 1: rivers were 'biologically dead, containing almost no fish'."},
            {"id": "q2", "type": "tfng", "text": "The recovery of fish in the Thames was mainly the result of restocking programmes.", "answer": "FALSE", "explanation": "Paragraph 2: recovery was due to oxygen levels 'rather than' restocking."},
            {"id": "q3", "type": "tfng", "text": "Copenhagen's public swimming areas were the first of their kind in Europe.", "answer": "NOT GIVEN", "explanation": "The text never says whether they were the first in Europe."},
            {"id": "q4", "type": "tfng", "text": "Dr Marsh believes that water which looks clean is not necessarily safe.", "answer": "TRUE", "explanation": "Paragraph 4: 'clean-looking water can still contain harmful bacteria'."},
            {"id": "q5", "type": "mcq", "text": "According to scientists, what was the main reason for the Thames's recovery?", "options": ["A. Fish were reintroduced", "B. Higher oxygen levels", "C. A decline in tourism", "D. Colder weather"], "answer": "B", "explanation": "Paragraph 2: recovery is attributed 'largely to improved oxygen levels'."},
            {"id": "q6", "type": "mcq", "text": "What was the effect of Copenhagen's public swimming areas?", "options": ["A. They reduced the amount of rainfall", "B. They removed microplastics from the harbour", "C. They made residents more interested in water quality", "D. They led to the closure of factories"], "answer": "C", "explanation": "Paragraph 3: it 'encouraged residents to take an interest in water quality'."},
            {"id": "q7", "type": "gap", "text": "Ageing drains still release untreated ___ during storms.", "answer": ["sewage"], "explanation": "Paragraph 3."},
            {"id": "q8", "type": "gap", "text": "Dr Marsh recommends green spaces such as ___ to absorb stormwater.", "answer": ["wetlands", "wetland"], "explanation": "Paragraph 4."},
        ],
    },
    {
        "id": "read-memory",
        "title": "Why We Forget: The Science of Memory",
        "level": "Band 6.0-7.0",
        "minutes": 12,
        "passage": [
            "Psychologists have long been interested in why people forget. In the 1880s, the German researcher Hermann Ebbinghaus memorised lists of meaningless syllables and tested himself at intervals. He discovered that forgetting is fastest soon after learning: within an hour, he had lost around half of what he had studied, and after a day he retained roughly a third.",
            "Later studies suggested that the way information is reviewed matters as much as the amount of time that passes. Learners who test themselves, rather than simply rereading notes, tend to remember more over the long term. This is known as the testing effect. Another useful strategy is spaced practice, in which study sessions are distributed over several days rather than concentrated into one long session, often called cramming.",
            "Sleep also plays an important role. Research at a university in Germany found that participants who slept after learning a set of word pairs recalled significantly more of them the next day than those who stayed awake. Researchers believe that during sleep the brain replays recent experiences, strengthening connections between neurons.",
            "Not all forgetting is a failure, however. Some scientists argue that forgetting helps the brain to prioritise important information and to avoid being overwhelmed by trivial details. A person who remembered everything, they suggest, would find it difficult to make decisions or to see general patterns.",
        ],
        "instructions": "Choose TRUE, FALSE or NOT GIVEN for questions 1-4, choose the correct letter for questions 5-6, and write ONE WORD ONLY for questions 7-8.",
        "questions": [
            {"id": "q1", "type": "tfng", "text": "Ebbinghaus used meaningful sentences in his experiments.", "answer": "FALSE", "explanation": "Paragraph 1: he used 'meaningless syllables'."},
            {"id": "q2", "type": "tfng", "text": "Most forgetting happens soon after learning.", "answer": "TRUE", "explanation": "Paragraph 1: 'forgetting is fastest soon after learning'."},
            {"id": "q3", "type": "tfng", "text": "Spaced practice has been shown to reduce stress levels.", "answer": "NOT GIVEN", "explanation": "Stress is never mentioned."},
            {"id": "q4", "type": "tfng", "text": "Some scientists believe that forgetting can be useful.", "answer": "TRUE", "explanation": "Paragraph 4: forgetting helps the brain prioritise information."},
            {"id": "q5", "type": "mcq", "text": "What is the 'testing effect'?", "options": ["A. Performing better in exams when relaxed", "B. Forgetting information after taking a test", "C. Remembering more by testing yourself rather than rereading", "D. Studying only the topics that will be tested"], "answer": "C", "explanation": "Paragraph 2."},
            {"id": "q6", "type": "mcq", "text": "What did the research in Germany find about sleep?", "options": ["A. Sleep made learning more difficult", "B. Participants who slept recalled more word pairs", "C. Participants who stayed awake recalled more", "D. Sleep had no effect on recall"], "answer": "B", "explanation": "Paragraph 3."},
            {"id": "q7", "type": "gap", "text": "Study sessions spread over several days are known as ___ practice.", "answer": ["spaced"], "explanation": "Paragraph 2."},
            {"id": "q8", "type": "gap", "text": "During sleep, the brain replays recent experiences, strengthening connections between ___.", "answer": ["neurons"], "explanation": "Paragraph 3."},
        ],
    },
]
