from flask import Blueprint, jsonify, request
import os
import json

from ..models import Project

edit_bp = Blueprint('edit', __name__, url_prefix='/edit')

@edit_bp.route('/<int:project_id>/intermediate2/<string:item_id>', methods=['PUT'])
def update_intermediate2_item(project_id, item_id):
    """
    更新 intermediate_path2 中指定 id 的条目
    """

    # ===== 1. 查询项目 =====
    project = Project.query.get_or_404(project_id)
    file_path = project.intermediate_path2

    # ===== 2. 校验路径 =====
    if not file_path:
        return jsonify({"error": "intermediate_path2 is empty"}), 400

    if not os.path.isabs(file_path):
        return jsonify({"error": "path is not absolute"}), 400

    if not os.path.isfile(file_path):
        return jsonify({"error": "file not found", "path": file_path}), 404

    # ===== 3. 读取前端数据 =====
    update_data = request.get_json()
    if not isinstance(update_data, dict):
        return jsonify({"error": "invalid request body"}), 400

    # 不允许修改 id
    update_data.pop("id", None)

    # ===== 4. 读取文件 =====
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return jsonify({
            "error": "failed to read json file",
            "detail": str(e)
        }), 500

    # ===== 5. 查找并更新 =====
    found = False
    updated_item = None

    for item in data:
        # ⚠️ 关键点：只处理有 id 的项
        if not isinstance(item, dict):
            continue

        if item.get("id") != item_id:
            continue

        for k, v in update_data.items():
            if k in ("label", "text", "type"):
                item[k] = v

        found = True
        updated_item = item
        break

    if not found:
        return jsonify({
            "error": "item not found or item has no id",
            "item_id": item_id
        }), 404

    # ===== 6. 写回文件 =====
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        return jsonify({
            "error": "failed to write json file",
            "detail": str(e)
        }), 500

    # ===== 7. 返回 =====
    return jsonify({
        "project_id": project.id,
        "item_id": item_id,
        "updated_item": updated_item
    })


def entities_to_bio(text: str, entities: list) -> str:
    """
    将 entities 列表逆向转换为 BIO 标签字符串

    参数:
    - text: 原始文本
    - entities: [{"type": "操作人", "start": 0, "end": 4}, ...]

    返回:
    - bio_str: 与文本长度相等的 BIO 标签字符串，以空格分隔
    """
    # 初始化全为 "O"
    bio_labels = ["O"] * len(text)

    for ent in entities:
        start = ent["start"]
        end = ent["end"]
        entity_type = ent["type"]

        if start < 0 or end > len(text) or start >= end:
            continue  # 跳过非法实体

        bio_labels[start] = f"B-{entity_type}"
        for i in range(start + 1, end):
            bio_labels[i] = f"I-{entity_type}"

    return " ".join(bio_labels)

@edit_bp.route('/<int:project_id>/annotation/<string:item_id>', methods=['PUT'])
def update_annotation_result_item(project_id, item_id):
    """
    更新单条 annotation 标注结果：
    前端 entities → 后端 BIO(label)
    """

    # ===== 1. 查询项目，获取文件路径 =====
    project = Project.query.get_or_404(project_id)
    file_path = project.intermediate_path3

    if not file_path or not os.path.isfile(file_path):
        return jsonify({
            "error": "annotation file not found",
            "path": file_path
        }), 404

    # ===== 2. 读取前端数据 =====
    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid request body"}), 400

    text = payload.get("text")
    entities = payload.get("entities")

    if entities is not None and not isinstance(entities, list):
        return jsonify({"error": "entities must be a list"}), 400

    # ===== 3. 读取原始文件 =====
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return jsonify({
            "error": "failed to read annotation file",
            "detail": str(e)
        }), 500

    # ===== 4. 查找并更新目标条目 =====
    found = False
    updated_item = None

    for item in data:
        if not isinstance(item, dict):
            continue

        if item.get("id") != item_id:
            continue

        # --- text 一般不变，但允许同步 ---
        final_text = text if text is not None else item.get("text", "")

        # --- entities → BIO ---
        if entities is not None:
            try:
                bio_label = entities_to_bio(final_text, entities)
            except Exception as e:
                return jsonify({
                    "error": "failed to convert entities to BIO",
                    "detail": str(e)
                }), 400
            item["label"] = bio_label

        item["text"] = final_text
        updated_item = item
        found = True
        break

    if not found:
        return jsonify({
            "error": "annotation item not found",
            "item_id": item_id
        }), 404

    # ===== 5. 写回文件 =====
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        return jsonify({
            "error": "failed to write annotation file",
            "detail": str(e)
        }), 500

    # ===== 6. 返回结果 =====
    return jsonify({
        "project_id": project_id,
        "item_id": item_id,
        "updated_item": updated_item
    })

def build_rule_text(rule: dict) -> str:
    """
    将结构化规则逆向转换回原始 DSL text
    rule: {
        "if": [{"field": "...", "value": "..."}, ...],
        "then": [{"field": "...", "value": "..."}, ...],
        "rule": "...",
        "focus": "...",
        "sourceId": "..."
    }
    返回值：字符串形式的 rule.text
    """
    def build_part(conds):
        return " and ".join(f'{c["field"]} is "{c["value"]}"' for c in conds)

    if_part = build_part(rule.get("if", []))
    then_part = build_part(rule.get("then", []))

    return f"if {if_part}\nthen {then_part}\n"
@edit_bp.route('/<int:project_id>/rule-synthesis/<string:item_id>', methods=['PUT'])
def update_rule_synthesis_result_item(project_id, item_id):
    """
    更新单条规则合成结果项：
    前端结构化 if/then → 后端 DSL text
    """

    # ===== 1. 查询项目，获取文件路径 =====
    project = Project.query.get_or_404(project_id)
    file_path = project.intermediate_path4

    if not file_path or not os.path.isfile(file_path):
        return jsonify({
            "error": "rule synthesis file not found",
            "path": file_path
        }), 404

    # ===== 2. 获取前端数据 =====
    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid request body"}), 400

    # ===== 3. 读取原始文件 =====
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return jsonify({
            "error": "failed to read rule synthesis file",
            "detail": str(e)
        }), 500

    rules = data.get("rules")
    if not isinstance(rules, list):
        return jsonify({"error": "invalid rules structure"}), 500

    # ===== 4. 查找并更新目标 rule =====
    found = False
    updated_rule = None

    for rule_item in rules:
        if not isinstance(rule_item, dict):
            continue

        if rule_item.get("rule") != item_id:
            continue

        # --- 合并更新字段 ---
        rule_item["focus"] = payload.get("focus", rule_item.get("focus"))
        rule_item["sourceId"] = payload.get("sourceId", rule_item.get("sourceId"))

        # --- 构造结构化 rule 用于生成 text ---
        structured_rule = {
            "rule": rule_item.get("rule"),
            "focus": rule_item.get("focus"),
            "sourceId": rule_item.get("sourceId"),
            "if": payload.get("if", []),
            "then": payload.get("then", [])
        }

        try:
            rule_text = build_rule_text(structured_rule)
        except Exception as e:
            return jsonify({
                "error": "failed to build rule text",
                "detail": str(e)
            }), 400

        rule_item["text"] = rule_text

        updated_rule = rule_item
        found = True
        break

    if not found:
        return jsonify({
            "error": "rule not found",
            "rule": item_id
        }), 404

    # ===== 5. 写回文件 =====
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        return jsonify({
            "error": "failed to write rule synthesis file",
            "detail": str(e)
        }), 500

    # ===== 6. 返回结果 =====
    return jsonify({
        "project_id": project_id,
        "rule": item_id,
        "updated_rule": updated_rule
    })

def build_rule_text5(rule: dict) -> str:
    """
    将 parse_rule_text5 得到的结构化 if/then 逆向还原为 DSL text
    （operator 固定为 is）

    rule: {
        "if": [{"field": "...", "value": "..."}, ...],
        "then": [{"field": "...", "value": "..."}, ...]
    }

    返回：
    if xxx is 'yyy' and ...
    then xxx is 'yyy'
    """

    def build_part(conds):
        if not conds:
            return ""
        return " and ".join(
            f"{c['field']} is '{c['value']}'"
            for c in conds
            if "field" in c and "value" in c
        )

    if_part = build_part(rule.get("if", []))
    then_part = build_part(rule.get("then", []))

    if if_part and then_part:
        return f"if {if_part}\nthen {then_part}"
    elif if_part:
        return f"if {if_part}"
    elif then_part:
        return f"then {then_part}"
    else:
        return ""

@edit_bp.route("/<project_id>/operationalize-rules/<item_id>", methods=["PUT"])
def update_operationalize_rules_item(project_id, item_id):
    """
    更新单条 Operationalize Rules 结果
    - item_id = rule
    - 前端传结构化 if / then
    - 后端存 text
    """

    data = request.get_json(force=True) or {}

    project = Project.query.get_or_404(project_id)
    operationalize_rules_path = project.intermediate_path5

    if not operationalize_rules_path or not os.path.exists(operationalize_rules_path):
        return jsonify({"error": "operationalize rules file not found"}), 404

    # 2️⃣ 读取文件
    with open(operationalize_rules_path, "r", encoding="utf-8") as f:
        rules = json.load(f)

    if not isinstance(rules, list):
        return jsonify({"error": "invalid rules file format"}), 400

    updated = False

    # 3️⃣ 查找并更新对应 rule
    for rule_item in rules:
        if rule_item.get("rule") != item_id:
            continue

        # —— 普通字段（可选更新）——
        for key in ("focus", "sourceId", "rule"):
            if key in data:
                rule_item[key] = data[key]

        # —— if / then → text（关键）——
        if "if" in data or "then" in data:
            structured_rule = {
                "if": data.get("if", []),
                "then": data.get("then", [])
            }
            rule_item["text"] = build_rule_text5(structured_rule) + "\n"

        updated = True
        break

    if not updated:
        return jsonify({"error": f"rule {item_id} not found"}), 404

    # 4️⃣ 写回文件
    with open(operationalize_rules_path, "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)

    return jsonify({
        "success": True,
        "rule": item_id
    })
