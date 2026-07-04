import os
import tempfile
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from ticket_copilot.models import (
    CATEGORIES, PRIORITIES, TEAMS, TicketAnalysis, TicketInput,
)
from ticket_copilot.service import TicketService
from ticket_copilot.storage import TicketStore

load_dotenv()
SERVICE = TicketService()
STORE = TicketStore()
HISTORY_FIELDS = [
    "id", "ticket_id", "subject", "summary", "category",
    "priority", "team", "reply_draft", "created_at",
]


async def analyze_one(ticket_id: str, subject: str, content: str):
    try:
        result = await SERVICE.analyze(
            TicketInput(ticket_id=ticket_id, subject=subject, content=content)
        )
        return (
            result.summary, result.category, result.priority,
            result.team, result.reply_draft, "✅ 分析完成，请检查并编辑后保存。",
        )
    except Exception as exc:
        raise gr.Error(str(exc)) from exc


def save_one(ticket_id, subject, content, summary, category, priority, team, reply):
    try:
        ticket = TicketInput(ticket_id=ticket_id, subject=subject, content=content)
        analysis = TicketAnalysis(
            summary=summary, category=category, priority=priority,
            team=team, reply_draft=reply,
        )
        record_id = STORE.save(ticket, analysis)
        return f"✅ 已确认并保存，记录 ID：{record_id}"
    except Exception as exc:
        raise gr.Error(str(exc)) from exc


def load_history():
    return [[row.get(field, "") for field in HISTORY_FIELDS] for row in STORE.history()]


async def analyze_batch(source):
    if not source:
        raise gr.Error("请先上传 CSV 文件。")
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as output:
            destination = output.name
        success, failed = await SERVICE.analyze_csv(Path(source), destination)
        return destination, f"✅ 处理完成：成功 {success} 条，失败 {failed} 条。"
    except Exception as exc:
        raise gr.Error(str(exc)) from exc


def build_app() -> gr.Blocks:
    with gr.Blocks(title="智能客服工单助手") as demo:
        gr.Markdown("# AI Ticket Triage & Reply Copilot\n结构化分类、人工校对、历史记录与 CSV 批处理")
        with gr.Tab("单条工单"):
            ticket_id = gr.Textbox(label="工单编号")
            subject = gr.Textbox(label="标题")
            content = gr.Textbox(label="工单正文", lines=7)
            analyze_button = gr.Button("AI 分析", variant="primary")
            summary = gr.Textbox(label="摘要")
            with gr.Row():
                category = gr.Dropdown(CATEGORIES, label="类别")
                priority = gr.Dropdown(PRIORITIES, label="优先级")
                team = gr.Dropdown(TEAMS, label="处理团队")
            reply = gr.Textbox(label="回复草稿", lines=8)
            with gr.Row():
                save_button = gr.Button("确认并保存")
                single_status = gr.Markdown()
            analyze_button.click(
                analyze_one,
                [ticket_id, subject, content],
                [summary, category, priority, team, reply, single_status],
            )
            save_button.click(
                save_one,
                [ticket_id, subject, content, summary, category, priority, team, reply],
                single_status,
            )

        with gr.Tab("历史记录"):
            refresh = gr.Button("刷新")
            history = gr.Dataframe(
                headers=HISTORY_FIELDS, value=[], interactive=False, wrap=True,
            )
            refresh.click(load_history, outputs=history)

        with gr.Tab("CSV 批处理"):
            gr.Markdown("上传含 `ticket_id`、`subject`、`content` 的 CSV，单次最多 50 条。")
            source = gr.File(label="CSV 文件", file_types=[".csv"], type="filepath")
            batch_button = gr.Button("开始处理", variant="primary")
            batch_status = gr.Markdown()
            result_file = gr.File(label="结果 CSV")
            batch_button.click(analyze_batch, source, [result_file, batch_status])
    return demo


if __name__ == "__main__":
    os.environ["NO_PROXY"] = f"{os.getenv('NO_PROXY', '')},localhost,127.0.0.1"
    build_app().launch(server_name="127.0.0.1")
