import laya
import json

agent = laya.Agent()

def classify(title: str, description: str, source_type: str) -> dict:
    # agent = laya.Agent()

    state = f"Title: {title}\nDescription: {description[:4000]}\nSource Type: {source_type}"

    questions = {
        "topic": {
            "type": "choice",
            "instructions": "Determine the primary topic of the content.",
            "criteria": {
                "AI": "machine learning, neural networks, AI, LLMs, agents",

                "Programming": "software engineering, coding, APIs, architecture",

                "Psychology": "human behaviour, cognition, habits, motivation",

                "Neuroscience": "brain, neurons, dopamine, memory systems",

                "Business": "companies, startups, management, marketing",

                "Economics": "markets, incentives, finance, economic systems",

                "Design": "UX, UI, product design, aesthetics",

                "Science": "scientific research not fitting other categories"
            }
        },
        "subtopic": {
            "type": "choice",
            "instructions": "Determine the primary subtopic.",
            "criteria": {

                "Habits": "habit formation and routines",

                "Motivation": "goals, incentives, drive",

                "Decision Making": "choices, biases, judgment",

                "Learning": "skill acquisition and education",

                "Attention": "focus, distraction, concentration",

                "Memory": "recall and storage of knowledge"
            }
        },
        "depth": {
            "type": "choice",
            "instructions":
                "Determine the difficulty level of the content.",

            "criteria": {

                "Beginner":
                    "introductory explanations with little assumed knowledge",

                "Intermediate":
                    "some prerequisites required",

                "Advanced":
                    "research-level or expert-level material"
            }
        }
    }

    result = agent.predict(state, questions)

    return {
        "topic": result['answers']['topic']['choice'],
        "subtopic": result['answers']['subtopic']['choice'],
        "depth": result['answers']['depth']['choice']
    }

# print(classify("The Role of Dopamine in Habit Formation", "Dopamine is a neurotransmitter that plays a crucial role in the brain's reward system...", "Article"))

# def classify(title: str, description: str, source_type: str) -> dict:
#     return {
#         "topic": "AI",
#         "subtopic": "Learning",
#         "depth": "Beginner"
#     }