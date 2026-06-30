from pydantic import BaseModel, Field


class PullRequestDescription(BaseModel):
    title: str = Field(description="A concise, descriptive PR title following conventional commits")
    summary: str = Field(description="1-3 sentence summary of what this PR does and why")
    changes: list[str] = Field(description="Bullet list of specific changes made")
    testing: list[str] = Field(description="Testing approach and test scenarios covered")
    rollback_plan: str = Field(description="Steps to safely rollback this change")
    related_issues: list[str] = Field(description="Related Jira ticket keys")
    risks: list[str] = Field(description="Potential risks and mitigations")
