from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CATEGORIES = ["账户访问", "账单退款", "技术问题", "产品使用", "功能建议", "投诉反馈", "其他"]
PRIORITIES = ["紧急", "高", "普通", "低"]
TEAMS = ["账户团队", "账单团队", "技术支持", "产品团队", "客户成功"]

Category = Literal["账户访问", "账单退款", "技术问题", "产品使用", "功能建议", "投诉反馈", "其他"]
Priority = Literal["紧急", "高", "普通", "低"]
Team = Literal["账户团队", "账单团队", "技术支持", "产品团队", "客户成功"]


class TicketInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    ticket_id: str = Field(min_length=1)
    subject: str = ""
    content: str = Field(min_length=1)


class TicketAnalysis(BaseModel):
    summary: str = Field(min_length=1, description="工单核心问题的一句话摘要")
    category: Category
    priority: Priority
    team: Team
    reply_draft: str = Field(min_length=1, description="可直接编辑的客服回复草稿")
