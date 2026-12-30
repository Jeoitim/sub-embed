import os
import re
import yaml

from runtime_manager import APP_VERSION, is_version_at_least

SUPPORTED_SCHEMA_VERSION = 1


class PresetParser:
    @staticmethod
    def _coerce_schema_version(raw_value) -> int:
        if raw_value is None or isinstance(raw_value, bool):
            return 1
        try:
            version = int(raw_value)
            return version if version >= 1 else 1
        except (ValueError, TypeError):
            return SUPPORTED_SCHEMA_VERSION + 1

    @staticmethod
    def parse_preset(file_path):
        """
        解析预设文件。支持传统命令行预设与新型 Vpy 预设，并校验 schema_version 与 min_core_version。
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"预设文件不存在: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.splitlines()

        # 1. 提取首行说明
        desc = ""
        if lines and lines[0].strip().startswith('#'):
            desc = lines[0].strip().lstrip('#').strip()

        # 2. 提取可选 YAML 元数据（Vpy 预设与传统预设均支持）
        metadata = {}
        custom_match = re.search(r'\$custom-start(.*?)\$custom-end', content, re.DOTALL)
        if custom_match:
            try:
                parsed_meta = yaml.safe_load(custom_match.group(1))
                if isinstance(parsed_meta, dict):
                    metadata = parsed_meta
            except Exception as e:
                print(f"解析 YAML 元数据失败: {e}")

        # 3. 校验 schema_version 与 min_core_version 契约
        schema_version = PresetParser._coerce_schema_version(metadata.get("schema_version"))
        raw_min_core = metadata.get("min_core_version")
        min_core_version = str(raw_min_core).strip() if raw_min_core is not None and str(raw_min_core).strip() else None

        is_compatible = True
        incompatibility_reason = None
        if schema_version > SUPPORTED_SCHEMA_VERSION:
            is_compatible = False
            incompatibility_reason = "schema_version"
        elif min_core_version and not is_version_at_least(APP_VERSION, min_core_version):
            is_compatible = False
            incompatibility_reason = "min_core_version"

        # 4. 判断是否为 Vpy 预设并提取模板
        is_vpy = '$vpy-start' in content
        vpy_template = ""
        cmd_template = ""

        remaining = re.sub(r'\$custom-start.*?\$custom-end', '', content, flags=re.DOTALL)

        if is_vpy:
            vpy_match = re.search(r'\$vpy-start(.*?)\$vpy-end', remaining, re.DOTALL)
            if vpy_match:
                vpy_template = vpy_match.group(1).strip()

            remaining = re.sub(r'\$vpy-start.*?\$vpy-end', '', remaining, flags=re.DOTALL)
            for line in remaining.splitlines():
                line_stripped = line.strip()
                if line_stripped and not line_stripped.startswith('#') and not line_stripped.startswith('$'):
                    cmd_template = line_stripped
                    break
        else:
            # 传统命令行预设：去掉首行注释与可选 YAML 区块后的所有有效行拼接为命令模板
            cmd_lines = []
            for line in remaining.splitlines():
                line_stripped = line.strip()
                if line_stripped and not line_stripped.startswith('#') and not line_stripped.startswith('$'):
                    cmd_lines.append(line_stripped)
            cmd_template = " ".join(cmd_lines)

        return {
            "is_vpy": is_vpy,
            "desc": desc,
            "metadata": metadata,
            "vpy_template": vpy_template,
            "cmd_template": cmd_template,
            "schema_version": schema_version,
            "min_core_version": min_core_version,
            "is_compatible": is_compatible,
            "incompatibility_reason": incompatibility_reason,
        }

    @staticmethod
    def compile_vpy_script(template, values):
        """
        编译 Vpy 模板，将 {parameter_id} 替换为用户输入的实际 Python 类型值或系统绝对路径。
        """
        path_keys = {"input_v", "input_s", "preset_dir", "components_dir", "preset_components_dir"}

        def replace_placeholder(match):
            param_id = match.group(1).strip()
            if ":" in param_id:
                param_id = param_id.split(":", 1)[0].strip()

            if param_id in values:
                val = values[param_id]
                if val is None:
                    return "None"

                if param_id in path_keys:
                    return str(val).replace("\\", "/")

                if isinstance(val, bool):
                    return "True" if val else "False"
                elif isinstance(val, str):
                    escaped_str = val.replace('\\', '\\\\').replace('"', '\\"')
                    return f'"{escaped_str}"'
                else:
                    return str(val)
            return match.group(0)

        return re.sub(r'\{([^}]+)\}', replace_placeholder, template)
