from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from pathlib import Path

from crewai_tools import (
    DirectoryReadTool,
    FileReadTool,
    DirectorySearchTool,
    JSONSearchTool
)


@CrewBase
class RemoteDiagnostic():
    """CT Remote Diagnostics & Root Cause Analyzer crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # =========================
    # AGENTS
    # =========================

    @agent
    def scan_context_builder(self) -> Agent:
        return Agent(
            config=self.agents_config["scan_context_builder"],  # type: ignore[index]
            verbose=True
        )

    @agent
    def evidence_retriever(self) -> Agent:
        """
        Tools must be created here because CrewAI may build agents before before_kickoff runs.
        We lock tools to the local synthetic context directory.
        """
        base_dir = Path(__file__).resolve().parent  # .../src/remote_diagnostic
        context_dir = str(base_dir / "data")        # .../src/remote_diagnostic/data

        dir_read_tool = DirectoryReadTool(directory=context_dir)
        file_read_tool = FileReadTool()
        dir_rag_tool = DirectorySearchTool(directory=context_dir)
        json_rag_tool = JSONSearchTool()

        return Agent(
            config=self.agents_config["evidence_retriever"],  # type: ignore[index]
            verbose=True,
            tools=[dir_read_tool, file_read_tool, dir_rag_tool, json_rag_tool]
        )

    @agent
    def root_cause_ranker(self) -> Agent:
        return Agent(
            config=self.agents_config["root_cause_ranker"],  # type: ignore[index]
            verbose=True
        )

    @agent
    def remote_action_planner(self) -> Agent:
        return Agent(
            config=self.agents_config["remote_action_planner"],  # type: ignore[index]
            verbose=True
        )

    @agent
    def ticket_triage_decider(self) -> Agent:
        return Agent(
            config=self.agents_config["ticket_triage_decider"],  # type: ignore[index]
            verbose=True
        )

    @agent
    def report_generator(self) -> Agent:
        return Agent(
            config=self.agents_config["report_generator"],  # type: ignore[index]
            verbose=True
        )

    # =========================
    # TASKS
    # =========================

    @task
    def scan_context_builder_task(self) -> Task:
        return Task(config=self.tasks_config["scan_context_builder_task"])  # type: ignore[index]

    @task
    def evidence_retriever_task(self) -> Task:
        return Task(config=self.tasks_config["evidence_retriever_task"])  # type: ignore[index]

    @task
    def root_cause_ranker_task(self) -> Task:
        return Task(config=self.tasks_config["root_cause_ranker_task"])  # type: ignore[index]

    @task
    def remote_action_planner_task(self) -> Task:
        return Task(config=self.tasks_config["remote_action_planner_task"])  # type: ignore[index]

    @task
    def ticket_triage_decider_task(self) -> Task:
        return Task(config=self.tasks_config["ticket_triage_decider_task"])  # type: ignore[index]

    @task
    def report_generator_task(self) -> Task:
        return Task(config=self.tasks_config["report_generator_task"])  # type: ignore[index]

    # =========================
    # CREW
    # =========================

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
