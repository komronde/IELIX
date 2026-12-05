"""Speaking prompt bank (Parts 1-3)."""

SPEAKING_PROMPTS: list[dict] = [
    # Part 1 -----------------------------------------------------------------
    {"id": "s1-hometown", "part": "part1", "topic": "Hometown", "seconds": 120, "questions": [
        "Where is your hometown?", "What do you like most about living there?",
        "Has your hometown changed much in recent years?", "Would you like to live there in the future? Why or why not?"]},
    {"id": "s1-study", "part": "part1", "topic": "Work or study", "seconds": 120, "questions": [
        "Do you work or are you a student?", "Why did you choose this job or subject?",
        "What is the most difficult part of it?", "What would you like to do in the future?"]},
    {"id": "s1-food", "part": "part1", "topic": "Food and cooking", "seconds": 120, "questions": [
        "What kind of food do you enjoy eating?", "Do you cook at home?",
        "Is there any food you disliked as a child but like now?", "How often do you eat out?"]},
    {"id": "s1-tech", "part": "part1", "topic": "Technology", "seconds": 120, "questions": [
        "How much time do you spend on your phone every day?", "What apps do you use the most?",
        "Do you think people rely too much on technology?", "Which piece of technology could you not live without?"]},
    {"id": "s1-travel", "part": "part1", "topic": "Travel", "seconds": 120, "questions": [
        "Do you enjoy travelling?", "What was the last place you visited?",
        "Do you prefer travelling alone or with others?", "Which country would you most like to visit?"]},
    # Part 2 -----------------------------------------------------------------
    {"id": "s2-teacher", "part": "part2", "topic": "A teacher who influenced you", "seconds": 120,
     "cue_card": {"title": "Describe a teacher who has influenced you.",
                  "bullets": ["who the teacher was", "what subject they taught", "what made them special", "and explain how they influenced you"]}},
    {"id": "s2-place", "part": "part2", "topic": "A place you want to visit", "seconds": 120,
     "cue_card": {"title": "Describe a place you would like to visit in the future.",
                  "bullets": ["where it is", "how you learned about it", "what you would do there", "and explain why you want to go there"]}},
    {"id": "s2-skill", "part": "part2", "topic": "A skill you learned", "seconds": 120,
     "cue_card": {"title": "Describe a useful skill you have learned.",
                  "bullets": ["what the skill is", "when and how you learned it", "who helped you", "and explain why it is useful"]}},
    {"id": "s2-gift", "part": "part2", "topic": "A memorable gift", "seconds": 120,
     "cue_card": {"title": "Describe a gift you gave or received that was important to you.",
                  "bullets": ["what the gift was", "who gave it and when", "why it was given", "and explain why it was important"]}},
    {"id": "s2-book", "part": "part2", "topic": "A book or film", "seconds": 120,
     "cue_card": {"title": "Describe a book or film that made a strong impression on you.",
                  "bullets": ["what it was about", "when you read or watched it", "what happened in it", "and explain why it impressed you"]}},
    # Part 3 -----------------------------------------------------------------
    {"id": "s3-education", "part": "part3", "topic": "Education and teachers", "seconds": 150, "questions": [
        "What qualities make a good teacher?", "Do you think technology will replace teachers in the future?",
        "How has education changed compared with your parents' generation?"]},
    {"id": "s3-travel", "part": "part3", "topic": "Tourism and the environment", "seconds": 150, "questions": [
        "What are the positive and negative effects of tourism on local communities?",
        "Should governments limit the number of tourists in popular places?",
        "How might travel change over the next 30 years?"]},
    {"id": "s3-skills", "part": "part3", "topic": "Skills and work", "seconds": 150, "questions": [
        "Which skills are most important for young people today?", "Is it better to learn skills at school or on the job?",
        "Will automation make some skills less valuable?"]},
    {"id": "s3-media", "part": "part3", "topic": "Media and culture", "seconds": 150, "questions": [
        "Why do people enjoy stories in books and films?", "Do you think reading habits are declining? Why?",
        "How does the media influence the way people think?"]},
]
