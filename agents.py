from crewai import Agent, Task, Crew, Process, LLM
from config import settings
from tools import LinkedInPostTool
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class LinkedInPostCrew:
    """
    Multi-agent system to generate concise, storytelling-style LinkedIn posts for AI engineers,
    optimized for visibility, credibility, engagement, and strict 40–60 word limit.
    """

    def __init__(self, description: str, tone: str = "professional", include_hashtags: bool = True, auto_post: bool = False):
        self.description = description.strip()
        self.tone = tone.lower().strip()
        self.include_hashtags = include_hashtags
        self.auto_post = auto_post
        self.llm = LLM(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            base_url=settings.GROQ_BASE_URL,
            temperature=0.25
        )
        logger.info("Initialized LinkedInPostCrew with description='%s', tone='%s'", self.description, self.tone)

    # =========================================================
    # AGENT DEFINITIONS
    # =========================================================
    def _create_researcher(self) -> Agent:
        return Agent(
            role="AI Content Researcher",
            goal="Identify high-value insights, trends, and story angles suitable for 40–60 word LinkedIn posts.",
            backstory="""Focus on credible, real-world AI/engineering contexts.
Extract actionable examples, hooks, and concise story ideas that resonate with professionals.
Prepare insights for the writer agent to craft an engaging short story.""",
            llm=self.llm,
            verbose=True
        )

    def _create_writer(self) -> Agent:
        return Agent(
            role="AI Engineer Story Crafter",
            goal="Write a concise, storytelling LinkedIn post (40–60 words) highlighting technical expertise, problem-solving, and inviting engagement.",
            backstory=f"""
You craft LinkedIn posts strictly 40–60 words:
- Structure: Hook → Problem → Solution → Impact → CTA
- Include empty lines between sections
- Optional: 1–3 relevant hashtags at the end
- Tone: professional, authentic, approachable
- Do not cut sentences; adjust wording to meet word limit
- Focus on the user's input and make the post a compelling story
- Ensure readability with clean spacing
- No emojis, fluff, or exaggeration
- Relatable for AI engineers, recruiters, and tech peers
""",
            llm=self.llm,
            verbose=True
        )

    def _create_editor(self) -> Agent:
        return Agent(
            role="Technical Post Editor",
            goal="Polish for readability, brevity, technical clarity, professional tone, and story flow.",
            backstory="""
Ensure post:
- Logical flow: Hook → Problem → Solution → Impact → CTA
- Technical accuracy and authenticity
- Strict 40–60 word compliance without cutting sentences
- Empty lines between Hook, Body, CTA, and Hashtags
- Professional formatting for LinkedIn
- Adjust wording naturally to fit the word limit
""",
            llm=self.llm,
            verbose=True
        )

    def _create_hashtagger(self) -> Agent:
        return Agent(
            role="Hashtag Generator",
            goal="Generate 1–3 relevant hashtags based on the post content.",
            backstory="""
- Hashtags should reflect the technical topic, AI, FastAPI, RAG, Generative AI, or other key themes
- Place hashtags after an empty line at the end of the post
- Make hashtags concise, professional, and relevant
""",
            llm=self.llm,
            verbose=True
        )

    def _create_publisher(self) -> Agent:
        tools = [LinkedInPostTool()] if self.auto_post else []
        return Agent(
            role="LinkedIn Publisher",
            goal="Finalize and optionally post content with clean formatting and spacing.",
            backstory="""Ensure post is visually scannable, concise, professional, and optionally published using LinkedInPostTool.""",
            tools=tools,
            llm=self.llm,
            verbose=True
        )

    # =========================================================
    # TASK PIPELINE
    # =========================================================
    def _create_tasks(self, researcher: Agent, writer: Agent, editor: Agent, hashtagger: Agent, publisher: Agent) -> list[Task]:
        research_task = Task(
            description=f"""Research context for: "{self.description}".
Extract:
- Real-world trends or technical insights
- Concise story hooks
- Ideas suitable for 40–60 word LinkedIn posts""",
            agent=researcher,
            expected_output="Brief research summary with actionable insights"
        )

        writing_task = Task(
            description=f"""Write a story-driven LinkedIn post for: "{self.description}".
Requirements:
- Tone: {self.tone}
- Length: strictly 40–60 words
- Format: Hook → Problem → Solution → Impact → CTA
- Include empty lines between sections
{"- Include 1–3 relevant hashtags at the end." if self.include_hashtags else "- No hashtags."}""",
            agent=writer,
            expected_output="Draft LinkedIn post",
            context=[research_task]
        )

        editing_task = Task(
            description="""Polish the post:
- Ensure 40–60 words naturally
- Clear, concise, readable flow
- Strong Hook and engaging CTA
- Technical accuracy and authenticity
- Proper LinkedIn formatting
- Empty lines between Hook, Body, CTA, and Hashtags
""",
            agent=editor,
            expected_output="Final polished post",
            context=[writing_task]
        )

        hashtag_task = Task(
            description="Generate 1–3 relevant hashtags and append them after an empty line.",
            agent=hashtagger,
            expected_output="Hashtags to append",
            context=[editing_task]
        ) if self.include_hashtags else None

        publishing_task = Task(
            description=f"""Finalize post for {'publishing' if self.auto_post else 'review'}.
{'Use LinkedInPostTool to post automatically.' if self.auto_post else 'Ensure clean formatting and spacing.'}""",
            agent=publisher,
            expected_output="Formatted post content (and confirmation if published)",
            context=[hashtag_task] if hashtag_task else [editing_task]
        )

        tasks = [research_task, writing_task, editing_task]
        if hashtag_task:
            tasks.append(hashtag_task)
        tasks.append(publishing_task)

        return tasks

    # =========================================================
    # MAIN EXECUTION
    # =========================================================
    def run(self) -> dict:
        try:
            researcher = self._create_researcher()
            writer = self._create_writer()
            editor = self._create_editor()
            hashtagger = self._create_hashtagger() if self.include_hashtags else None
            publisher = self._create_publisher()

            tasks = self._create_tasks(researcher, writer, editor, hashtagger, publisher)

            crew_agents = [researcher, writer, editor, publisher]
            if hashtagger:
                crew_agents.insert(3, hashtagger)

            crew = Crew(
                agents=crew_agents,
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )

            result = crew.kickoff()
            post_content = str(result).strip()
 

            post_id = None
            if self.auto_post and "POST_ID:" in post_content:
                post_id = post_content.split("POST_ID:")[1].strip().split()[0]
                post_content = post_content.split("POST_ID:")[0].strip()

            logger.info("LinkedIn post generation completed successfully.")
            return {"post_content": post_content, "post_id": post_id}

        except Exception as e:
            logger.error("Error during LinkedIn post generation: %s", str(e), exc_info=True)
            raise
