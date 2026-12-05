"""Listening test bank. Audio is synthesised on demand with Gemini TTS and cached on disk.
The script is only revealed to the candidate after submission."""

LISTENING_TESTS: list[dict] = [
    {
        "id": "listen-gym",
        "title": "Joining the University Gym",
        "section": "Section 1 · Everyday conversation",
        "level": "Band 5.0-6.0",
        "speakers": ["Anna", "Mark"],
        "script": (
            "Anna: Good morning, University Sports Centre. How can I help you?\n"
            "Mark: Hi, I'd like to join the gym. I'm a first-year student.\n"
            "Anna: Of course. We have two options. The standard membership is forty-five pounds a term and includes the gym and the swimming pool. The premium membership is seventy pounds a term and also includes fitness classes.\n"
            "Mark: I'm mainly interested in the gym. Do I need to book a time?\n"
            "Anna: No, the gym is open from six thirty in the morning until ten at night, and you can just walk in. The swimming pool is busier, so for that you do need to book online.\n"
            "Mark: Great. Is there an induction?\n"
            "Anna: Yes, every new member must attend a safety induction. The next one is on Thursday at four fifteen. It lasts forty minutes.\n"
            "Mark: Thursday is fine. What should I bring?\n"
            "Anna: Bring your student card and a pair of clean indoor trainers. Lockers cost a one-pound coin, which you get back afterwards.\n"
            "Mark: Perfect. Can I pay by card?\n"
            "Anna: Yes, but only at the desk. The online payment system is being updated until next month.\n"
            "Mark: OK, I'll pay now then."
        ),
        "instructions": "You will hear a student talking to a receptionist. Listen and answer questions 1-8. Write ONE WORD for the gaps.",
        "questions": [
            {"id": "q1", "type": "mcq", "text": "How much is the standard membership per term?", "options": ["A. £35", "B. £45", "C. £70"], "answer": "B", "explanation": "'forty-five pounds a term'"},
            {"id": "q2", "type": "gap", "text": "The premium membership also includes fitness ___.", "answer": ["classes"], "explanation": "'also includes fitness classes'"},
            {"id": "q3", "type": "mcq", "text": "What time does the gym open?", "options": ["A. 6:00", "B. 6:30", "C. 7:30"], "answer": "B", "explanation": "'six thirty in the morning'"},
            {"id": "q4", "type": "gap", "text": "To use the swimming pool, you must book ___.", "answer": ["online"], "explanation": "'you do need to book online'"},
            {"id": "q5", "type": "mcq", "text": "When is the next safety induction?", "options": ["A. Tuesday at 4:15", "B. Thursday at 4:15", "C. Thursday at 4:50"], "answer": "B", "explanation": "'Thursday at four fifteen'"},
            {"id": "q6", "type": "gap", "text": "The induction lasts ___ minutes. (number)", "answer": ["40", "forty"], "explanation": "'It lasts forty minutes'"},
            {"id": "q7", "type": "gap", "text": "Members should bring their student card and clean indoor ___.", "answer": ["trainers"], "explanation": "'a pair of clean indoor trainers'"},
            {"id": "q8", "type": "mcq", "text": "Why can't Mark pay online?", "options": ["A. The system is being updated", "B. His card is not accepted", "C. He has no account"], "answer": "A", "explanation": "'being updated until next month'"},
        ],
    },
    {
        "id": "listen-coast",
        "title": "Planning a Geography Presentation",
        "section": "Section 3 · Academic discussion",
        "level": "Band 6.0-7.0",
        "speakers": ["Emma", "Daniel"],
        "script": (
            "Emma: Hi Daniel, have you decided on a topic for the geography presentation?\n"
            "Daniel: Yes, I'm going to talk about coastal erosion on the east coast of England.\n"
            "Emma: That's a good choice. Why that area?\n"
            "Daniel: The cliffs there are made of soft clay, so some places lose about two metres every year. In one village, more than thirty houses have already fallen into the sea.\n"
            "Emma: That's shocking. What solutions will you discuss?\n"
            "Daniel: Three. First, sea walls, which are effective but extremely expensive. Second, rock barriers placed in front of the cliffs. And third, managed retreat, where people are moved away and the land is allowed to erode naturally.\n"
            "Emma: Which one do you think is best?\n"
            "Daniel: Honestly, I think managed retreat is the most realistic, because the other options cost millions and often just move the problem further along the coast.\n"
            "Emma: Remember you only have ten minutes, so don't include too much. And you should add a map.\n"
            "Daniel: Good idea. I'll also include a short video from the local council.\n"
            "Emma: Excellent. Send me your slides by Friday, and I'll give you feedback before the presentation on Monday."
        ),
        "instructions": "You will hear a tutor and a student discussing a presentation. Listen and answer questions 1-8.",
        "questions": [
            {"id": "q1", "type": "gap", "text": "The cliffs are made of soft ___.", "answer": ["clay"], "explanation": "'soft clay'"},
            {"id": "q2", "type": "gap", "text": "Some places lose about ___ metres every year. (number)", "answer": ["2", "two"], "explanation": "'about two metres every year'"},
            {"id": "q3", "type": "mcq", "text": "How many houses have fallen into the sea in one village?", "options": ["A. About 13", "B. More than 30", "C. About 300"], "answer": "B", "explanation": "'more than thirty houses'"},
            {"id": "q4", "type": "mcq", "text": "Which solution does Daniel think is most realistic?", "options": ["A. Sea walls", "B. Rock barriers", "C. Managed retreat"], "answer": "C", "explanation": "'managed retreat is the most realistic'"},
            {"id": "q5", "type": "mcq", "text": "Why does Daniel doubt the other options?", "options": ["A. They look ugly", "B. They are expensive and move the problem elsewhere", "C. They are illegal"], "answer": "B", "explanation": "'cost millions and often just move the problem'"},
            {"id": "q6", "type": "gap", "text": "The presentation can last only ten ___.", "answer": ["minutes"], "explanation": "'you only have ten minutes'"},
            {"id": "q7", "type": "gap", "text": "Emma suggests that Daniel adds a ___.", "answer": ["map"], "explanation": "'you should add a map'"},
            {"id": "q8", "type": "mcq", "text": "When must Daniel send his slides?", "options": ["A. Monday", "B. Friday", "C. Thursday"], "answer": "B", "explanation": "'Send me your slides by Friday'"},
        ],
    },
]
