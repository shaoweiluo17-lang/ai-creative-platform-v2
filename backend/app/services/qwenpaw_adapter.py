"""
QwenPaw 数据同步适配器

从 NAS 挂载的工作空间目录读取：
- chats.json → 会话元信息
- sessions/*.json → 会话详情（turns, timestamps, 内容）

适配器接口：
- fetch_call_logs(since) → 调用日志
- fetch_novels() → 小说数据（从 writer 工作空间）
"""
import json
import os
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)


class SyncAdapter(ABC):
    """同步适配器抽象基类"""

    @abstractmethod
    async def fetch_call_logs(self, since: Optional[datetime] = None) -> list[dict]:
        """拉取模型调用日志"""
        ...

    @abstractmethod
    async def fetch_novels(self) -> list[dict]:
        """拉取小说数据"""
        ...


class QwenPawFileAdapter(SyncAdapter):
    """
    从 QwenPaw 工作空间文件系统读取数据

    QwenPaw 数据目录结构：
    {workspace_root}/
      {agent_id}/
        chats.json          # 会话列表
        sessions/
          {session_id}.json # 会话详情
    """

    def __init__(self, workspace_root: str):
        self.root = Path(workspace_root)

    # ---- 文件读取辅助 ----
    def _read_json(self, path: Path) -> dict | list | None:
        try:
            if not path.exists():
                return None
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning('Failed to read %s: %s', path, e)
            return None

    def _list_workspaces(self) -> list[Path]:
        """列举所有工作空间目录"""
        if not self.root.exists():
            return []
        return [d for d in self.root.iterdir() if d.is_dir() and (d / 'chats.json').exists()]

    # ---- 调用日志提取 ----
    async def fetch_call_logs(self, since: Optional[datetime] = None) -> list[dict]:
        """
        从所有工作空间提取调用日志

        每个 session turn 中的 user 消息对应一次 LLM 调用。
        从 session 文件提取：
        - request_id: session_id + turn_index
        - agent_id: 工作空间目录名
        - start_time / end_time: 消息时间戳
        - status: 有 assistant 回复则为 success
        """
        logs = []
        for ws_dir in self._list_workspaces():
            agent_id = ws_dir.name
            sessions_dir = ws_dir / 'sessions'
            if not sessions_dir.is_dir():
                continue

            for session_file in sessions_dir.glob('*.json'):
                try:
                    data = self._read_json(session_file)
                    if not data or 'agent' not in data:
                        continue

                    memory_content = data.get('agent', {}).get('memory', {}).get('content', [])
                    session_id = session_file.stem[:128]

                    prev_timestamp = None
                    for turn_idx, turn in enumerate(memory_content):
                        if not isinstance(turn, list) or len(turn) < 2:
                            continue
                        user_msg = turn[0]
                        assistant_extra = turn[1]

                        if isinstance(user_msg, dict) and user_msg.get('role') == 'user':
                            req_time = _parse_timestamp(user_msg.get('timestamp', ''))

                            # 找对应的 assistant 回复（下一个 turn）
                            end_time = None
                            status = 'failed'
                            if turn_idx + 1 < len(memory_content):
                                next_turn = memory_content[turn_idx + 1]
                                if isinstance(next_turn, list) and len(next_turn) > 0:
                                    next_msg = next_turn[0]
                                    if isinstance(next_msg, dict) and next_msg.get('role') == 'assistant':
                                        end_time = _parse_timestamp(next_msg.get('timestamp', ''))
                                        status = 'success'

                            latency_ms = None
                            if req_time and end_time:
                                latency_ms = (end_time - req_time).total_seconds() * 1000

                            if since and req_time and req_time < since:
                                continue

                            # token 数从 assistant extra 中提取（如果有）
                            input_tokens = None
                            output_tokens = None
                            if isinstance(assistant_extra, dict):
                                usage = assistant_extra.get('usage', {})
                                input_tokens = usage.get('prompt_tokens')
                                output_tokens = usage.get('completion_tokens')

                            logs.append({
                                'request_id': f'{session_id}:{turn_idx}',
                                'provider': 'minimax-cn',
                                'model_name': 'MiniMax-M2.7',
                                'agent_id': agent_id,
                                'session_id': session_id,
                                'start_time': req_time or datetime.now(),
                                'end_time': end_time,
                                'latency_ms': round(latency_ms, 2) if latency_ms else None,
                                'status': status,
                                'input_tokens': input_tokens,
                                'output_tokens': output_tokens,
                                'total_tokens': (input_tokens or 0) + (output_tokens or 0) if (input_tokens and output_tokens) else None,
                            })
                except Exception as e:
                    logger.warning('Error parsing session %s: %s', session_file, e)

        logger.info('fetch_call_logs: found %d log entries from %d workspaces',
                     len(logs), len(list(self._list_workspaces())))
        return logs

    # ---- 小说数据提取 ----
    async def fetch_novels(self) -> list[dict]:
        """
        从 writer 工作空间提取小说数据

        查找产出目录中的小说文件（.md / .txt / novel_*.json）
        """
        novels = []
        writer_dir = self.root / 'writer'
        if not writer_dir.is_dir():
            return novels

        # 搜索小说相关文件
        for fpath in writer_dir.rglob('*'):
            if fpath.is_dir():
                continue
            name = fpath.name.lower()
            if not (name.endswith('.md') or name.endswith('.txt') or
                    name.startswith('novel_') or name.startswith('chapter_')):
                continue

            try:
                stat = fpath.stat()
                content = fpath.read_text(encoding='utf-8', errors='ignore')[:5000]
                word_count = len(content)
                title = fpath.stem

                novels.append({
                    'source': 'mo_bai',
                    'source_task_id': str(fpath.relative_to(writer_dir)),
                    'title': title,
                    'summary': content[:200],
                    'category': '',
                    'tags': 'auto-import',
                    'status': 'draft',
                    'word_count': word_count,
                    'raw_path': str(fpath),
                    'created_at': datetime.fromtimestamp(stat.st_mtime),
                })
            except Exception as e:
                logger.warning('Error reading novel file %s: %s', fpath, e)

        logger.info('fetch_novels: found %d novel files', len(novels))
        return novels


def _parse_timestamp(ts: str | None) -> Optional[datetime]:
    """解析 ISO 时间戳"""
    if not ts:
        return None
    for fmt in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%dT%H:%M:%S.%f'):
        try:
            return datetime.strptime(ts, fmt)
        except ValueError:
            continue
    return None
