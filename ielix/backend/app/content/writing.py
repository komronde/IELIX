"""Writing prompt bank. Task 1 (Academic) prompts ship with structured chart data that the
Mini App renders as an SVG chart and that is also sent to Gemini as text."""

WRITING_PROMPTS: list[dict] = [
    # Academic Task 1 ---------------------------------------------------------
    {
        "id": "w1-internet", "task": "task1", "exam_type": "academic",
        "title": "Household internet access",
        "prompt": "The chart below shows the percentage of households with internet access in four countries in 2005 and 2020. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.",
        "chart": {"kind": "bar", "title": "Households with internet access (%)", "unit": "%",
                  "labels": ["Brazil", "Germany", "Japan", "Nigeria"],
                  "series": [{"name": "2005", "values": [14, 62, 69, 4]}, {"name": "2020", "values": [83, 95, 91, 42]}]},
    },
    {
        "id": "w1-visitors", "task": "task1", "exam_type": "academic",
        "title": "Museum visitor numbers",
        "prompt": "The graph below shows the number of visitors (in thousands) to three city museums between 2018 and 2023. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.",
        "chart": {"kind": "line", "title": "Annual visitors (thousands)", "unit": "k",
                  "labels": ["2018", "2019", "2020", "2021", "2022", "2023"],
                  "series": [{"name": "Science Museum", "values": [420, 450, 120, 210, 380, 470]},
                             {"name": "Art Gallery", "values": [310, 320, 90, 150, 290, 340]},
                             {"name": "History Museum", "values": [250, 240, 70, 100, 180, 200]}]},
    },
    {
        "id": "w1-energy", "task": "task1", "exam_type": "academic",
        "title": "Sources of electricity",
        "prompt": "The chart below shows the share of electricity generated from three sources in a country between 2000 and 2020. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.",
        "chart": {"kind": "line", "title": "Share of electricity generation (%)", "unit": "%",
                  "labels": ["2000", "2005", "2010", "2015", "2020"],
                  "series": [{"name": "Coal", "values": [58, 52, 40, 27, 14]},
                             {"name": "Gas", "values": [30, 33, 36, 38, 35]},
                             {"name": "Renewables", "values": [6, 9, 16, 28, 44]}]},
    },
    # General Training Task 1 -------------------------------------------------
    {
        "id": "w1-letter-neighbour", "task": "task1", "exam_type": "general",
        "title": "Letter to a neighbour",
        "prompt": "You are going away for two weeks and need someone to look after your pet. Write a letter to your neighbour. In your letter: explain why you are writing; describe the pet and what it needs each day; say what you will give your neighbour in return. Begin your letter with 'Dear ...'.",
        "chart": None,
    },
    {
        "id": "w1-letter-complaint", "task": "task1", "exam_type": "general",
        "title": "Complaint to a company",
        "prompt": "You recently bought a household appliance online, but it arrived damaged. Write a letter to the company. In your letter: describe what you ordered and what is wrong; explain how the problem has affected you; say what you would like the company to do. Begin your letter with 'Dear Sir or Madam'.",
        "chart": None,
    },
    # Task 2 ------------------------------------------------------------------
    {"id": "w2-remote", "task": "task2", "exam_type": "both", "title": "Working from home", "chart": None,
     "prompt": "More and more people now work from home rather than in an office. Do the advantages of this trend outweigh the disadvantages? Give reasons for your answer and include any relevant examples from your own knowledge or experience."},
    {"id": "w2-education", "task": "task2", "exam_type": "both", "title": "University education", "chart": None,
     "prompt": "Some people think that university education should be free for everyone, while others believe students should pay for it. Discuss both views and give your own opinion."},
    {"id": "w2-environment", "task": "task2", "exam_type": "both", "title": "Individual vs government action", "chart": None,
     "prompt": "Some people say that the best way to protect the environment is for governments to introduce strict laws. Others believe individuals should take responsibility for their own actions. To what extent do you agree or disagree?"},
    {"id": "w2-technology", "task": "task2", "exam_type": "both", "title": "Children and technology", "chart": None,
     "prompt": "Children today spend a great deal of time using phones, tablets and computers. What problems does this cause, and what can be done to solve them?"},
    {"id": "w2-cities", "task": "task2", "exam_type": "both", "title": "Living in big cities", "chart": None,
     "prompt": "In many countries, young people are leaving rural areas to live in large cities. Why is this happening? Is it a positive or negative development?"},
    {"id": "w2-health", "task": "task2", "exam_type": "both", "title": "Public health", "chart": None,
     "prompt": "Some people believe that governments should spend money on promoting healthy lifestyles rather than on treating illness. To what extent do you agree or disagree?"},
    {"id": "w2-work", "task": "task2", "exam_type": "both", "title": "Job satisfaction", "chart": None,
     "prompt": "Some people think that job satisfaction is more important than a high salary when choosing a career. Others disagree. Discuss both views and give your own opinion."},
    {"id": "w2-tourism", "task": "task2", "exam_type": "both", "title": "International tourism", "chart": None,
     "prompt": "International tourism has brought enormous benefits to many places, but it has also caused problems. Do the benefits outweigh the problems?"},
]


def chart_to_text(chart: dict | None) -> str | None:
    if not chart:
        return None
    lines = [f"{chart['kind'].title()} chart: {chart['title']}", "Categories: " + ", ".join(chart["labels"])]
    for series in chart["series"]:
        values = ", ".join(f"{label}={value}" for label, value in zip(chart["labels"], series["values"]))
        lines.append(f"Series '{series['name']}': {values}")
    return "\n".join(lines)
