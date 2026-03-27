# backend/app/services/skill_registry.py
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ToolParameter:
    """工具参数定义"""
    name: str
    type: str
    description: str
    required: bool = False


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: List[ToolParameter] = field(default_factory=list)
    skill_name: str = ""


@dataclass
class SkillDefinition:
    """Skill 定义"""
    name: str
    version: str
    description: str
    author: str = ""
    license: str = ""
    tools: List[ToolDefinition] = field(default_factory=list)


class SkillRegistry:
    """Skill 注册中心"""

    def __init__(self, skills_dir: str):
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, SkillDefinition] = {}
        self.tools: Dict[str, ToolDefinition] = {}

    def load_all_skills(self) -> None:
        """加载所有 skills"""
        if not self.skills_dir.exists():
            print(f"Skills directory not found: {self.skills_dir}")
            return

        # 扫描目录查找 SKILL.md 文件
        for skill_dir in self.skills_dir.iterdir():
            if not skill_dir.is_dir():
                continue

            skill_md = skill_dir / "SKILL.md"
            if skill_md.exists():
                self._load_skill(skill_dir, skill_md)

        print(f"Loaded {len(self.skills)} skills, {len(self.tools)} tools")

    def _load_skill(
        self, skill_dir: Path, skill_md: Path
    ) -> None:
        """加载单个 skill"""
        try:
            content = skill_md.read_text(encoding="utf-8")

            # 解析 YAML frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml_content = parts[1]
                    frontmatter = yaml.safe_load(yaml_content)

                    skill = SkillDefinition(
                        name=frontmatter.get("name", skill_dir.name),
                        version=frontmatter.get("version", "1.0.0"),
                        description=frontmatter.get("description", ""),
                        author=frontmatter.get("author", ""),
                        license=frontmatter.get("license", ""),
                    )

                    # 解析 tools 字段 - 支持数组格式
                    tools_data = frontmatter.get("tools", [])
                    if isinstance(tools_data, list):
                        # tools 是数组格式
                        for tool_info in tools_data:
                            if isinstance(tool_info, dict):
                                tool_name = tool_info.get("name")
                                if tool_name:
                                    tool = self._parse_tool_from_array(
                                        tool_info, skill.name
                                    )
                                    if tool:
                                        skill.tools.append(tool)
                                        self.tools[tool.name] = tool

                    self.skills[skill.name] = skill

        except Exception as e:
            print(f"Error loading skill {skill_dir.name}: {e}")

    def _parse_tool_from_array(
        self, tool_info: dict, skill_name: str
    ) -> Optional[ToolDefinition]:
        """从数组格式解析工具定义"""
        name = tool_info.get("name")
        if not name:
            return None

        params = []
        params_schema = tool_info.get("parameters", {})
        properties = params_schema.get("properties", {})
        required_list = params_schema.get("required", [])

        for param_name, param_info in properties.items():
            if isinstance(param_info, dict):
                params.append(ToolParameter(
                    name=param_name,
                    type=param_info.get("type", "string"),
                    description=param_info.get("description", ""),
                    required=param_name in required_list,
                ))

        return ToolDefinition(
            name=name,
            description=tool_info.get("description", ""),
            parameters=params,
            skill_name=skill_name,
        )

    def get_tool(self, tool_name: str) -> Optional[ToolDefinition]:
        """获取工具定义"""
        return self.tools.get(tool_name)

    def to_mcp_servers(self, executor_path: str) -> Dict[str, Any]:
        """转换为 iflow MCP servers 配置格式"""
        mcp_servers = {}

        for skill_name, skill in self.skills.items():
            server_name = f"skill-{skill_name}"
            mcp_servers[server_name] = {
                "command": "python",
                "args": [executor_path],
                "env": {
                    "PYTHONPATH": str(self.skills_dir / "sapcli-skill" / "tools" / "sapcli"),
                },
            }

        return mcp_servers
