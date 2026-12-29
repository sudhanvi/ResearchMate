from pydantic import BaseModel, Field

class ProjectCreate(BaseModel):
    idea: str = Field(min_length=8, max_length=5000)
    audience: str = Field(default="phd", pattern="^(phd|research_assistant|student)$")
    title: str | None = Field(default=None, max_length=180)

class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)

class SectionUpdate(BaseModel):
    content: str = Field(min_length=1, max_length=20000)
