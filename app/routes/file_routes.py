import os
import io
import shutil
import zipfile
from datetime import datetime
from flask import Blueprint, request, redirect, url_for, flash, session, current_app, send_file, abort, jsonify, request
from app import db
from sqlalchemy.orm import joinedload

from app.models import FileRecord, User, Project

file_bp = Blueprint('file', __name__)

ALLOWED = {'pdf','txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED

@file_bp.route('/refresh_file_status/<int:file_id>', methods=['POST'])
def refresh_file_status(file_id):
    """
    刷新文件状态：
    - 没有项目 → pending
    - 有项目且至少一个项目未完成 → processing
    - 所有项目都完成 → done
    """
    file_rec = FileRecord.query.get(file_id)
    if not file_rec:
        return jsonify({"success": False, "message": "文件不存在"}), 404

    projects = Project.query.filter_by(file_record_id=file_id).all()

    if not projects:
        # 没有项目
        file_rec.status = 'pending'
    else:
        # 有项目，判断状态
        all_completed = all(p.status == 'completed' for p in projects)
        any_processing = any(p.status != 'completed' for p in projects)

        if all_completed:
            file_rec.status = 'done'
        elif any_processing:
            file_rec.status = 'processing'
        else:
            file_rec.status = 'pending'  # 兜底

    db.session.commit()
    return jsonify({"success": True, "file_status": file_rec.status})


@file_bp.route("/check_name", methods=["POST"])
def check_name():
    """检查数据库中是否存在同名文件（不区分用户）"""
    data = request.get_json()
    filename = data.get("filename")

    if not filename:
        return jsonify({"exists": False})

    # 查询同名文件
    files = FileRecord.query.filter_by(filename=filename).all()
    if not files:
        return jsonify({"exists": False})

    # 查询上传者信息
    file_list = []
    for f in files:
        user = User.query.get(f.user_id)
        file_list.append({
            "uploader": user.name if user else "未知用户",
            "upload_time": f.uploaded_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify({
        "exists": True,
        "files": file_list
    })



# app/routes/file_api.py
@file_bp.route('/upload_file', methods=['POST'])
def upload_file_api():
    """前端 axios 上传文件接口"""
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "请先登录"}), 401

    f = request.files.get('file')
    if not f or f.filename == '':
        return jsonify({"success": False, "message": "未选择文件"}), 400

    if not allowed_file(f.filename):
        return jsonify({"success": False, "message": "文件类型不允许"}), 400

    user_id = session['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404

    username = user.name
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    filename = f.filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    saved_name = f"{username}_{timestamp}_{filename}"
    saved_path = os.path.join(upload_folder, saved_name)
    f.save(saved_path)

    rec = FileRecord(
        user_id=user_id,
        filename=filename,
        file_type=filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown',
        upload_path=saved_path,
        status='pending'
    )
    db.session.add(rec)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "文件上传成功！",
        "file": {
            "id": rec.id,
            "filename": rec.filename,
            "file_type": rec.file_type,
            "path": rec.upload_path
        }
    })

def save_file_to_project(project, file_field_name, upload_folder_prefix):
    """
    通用函数：保存文件到本地并更新 Project 对应字段
    file_field_name: Project 表字段名，如 'upload_path'
    upload_folder_prefix: 文件保存名中前缀，方便区分
    """
    f = request.files.get('file')
    if not f or f.filename == '':
        return jsonify({"success": False, "message": "未选择文件"}), 400

    if not allowed_file(f.filename):
        return jsonify({"success": False, "message": "文件类型不允许"}), 400

    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "请先登录"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404

    username = user.name
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f.filename
    saved_name = f"{username}_{timestamp}_{filename}_{upload_folder_prefix}"
    saved_path = os.path.join(upload_folder, saved_name)
    f.save(saved_path)

    # 更新 Project 对应字段
    setattr(project, file_field_name, saved_path)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "文件上传成功！",
        "file": {
            "filename": filename,
            "path": saved_path
        }
    })


@file_bp.route('/upload_upload_path/<int:project_id>', methods=['POST'])
def upload_upload_path(project_id):
    """上传 upload_path 文件"""
    project = Project.query.get_or_404(project_id)
    return save_file_to_project(project, 'upload_path', 'upload_path')


@file_bp.route('/upload_new_document_path/<int:project_id>', methods=['POST'])
def upload_new_document_path(project_id):
    """上传 new_document_path 文件"""
    project = Project.query.get_or_404(project_id)
    return save_file_to_project(project, 'new_document_path', 'new_document')


@file_bp.route('/upload_old_test_case_path/<int:project_id>', methods=['POST'])
def upload_old_test_case_path(project_id):
    """上传 old_test_case_path 文件"""
    project = Project.query.get_or_404(project_id)
    return save_file_to_project(project, 'old_test_case_path', 'old_test_case')

@file_bp.route('/file')
def list_file():
    """文件列表 API（前后端分离版本）"""
    # ✅ 鉴权可改成基于 token 或 session
    if 'user_id' not in session:
        return jsonify({"error": "未登录"}), 401

    # --- 分页与筛选参数 ---
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search_type = request.args.get('search_type', 'filename', type=str)
    keyword = request.args.get('keyword', '', type=str).strip()
    status = request.args.get('status', '', type=str).strip()

    per_page = max(1, min(per_page, 100))

    # --- 基础查询 ---
    query = FileRecord.query.options(joinedload(FileRecord.user))

    # --- 搜索条件 ---
    if keyword:
        if search_type == 'filename':
            query = query.filter(FileRecord.filename.ilike(f"%{keyword}%"))
        elif search_type == 'uploader':
            query = query.join(FileRecord.user).filter(User.name.ilike(f"%{keyword}%"))

    # --- 状态筛选 ---
    if status:
        query = query.filter(FileRecord.status == status)

    # --- 排序 + 分页 ---
    pagination = query.order_by(FileRecord.uploaded_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # --- 构造响应数据 ---
    items = []
    for record in pagination.items:
        items.append({
            "id": record.id,
            "filename": record.filename,
            "file_type": record.file_type,
            "status": record.status,
            "uploaded_at": record.uploaded_at.strftime("%Y-%m-%d %H:%M:%S") if record.uploaded_at else None,
            "upload_path": record.upload_path,
            "user": {
                "name": record.user.name if record.user else "未知用户"
            }
        })

    return jsonify({
        "items": items,
        "total": pagination.total,
        "pages": pagination.pages,
        "page": pagination.page,
        "per_page": pagination.per_page
    })

    # except Exception as e:
    #     flash('获取历史记录时出错', 'danger')
    #     return redirect(url_for('index'))


# # 仅用户自己的文件可见
# @file_bp.route('/file')
# def list_file():
#     """仅用户自己的文件可见"""
#     if 'user_id' not in session:
#         flash('请先登录系统', 'warning')
#         return redirect(url_for('auth.login'))
#
#     # try:
#     # 获取分页参数
#     page = request.args.get('page', 1, type=int)
#     per_page = request.args.get('per_page', 20, type=int)
#     search_type = request.args.get('search_type', 'filename', type=str)
#     keyword = request.args.get('keyword', '', type=str).strip()
#     status = request.args.get('status', '', type=str).strip()
#
#     # 合法化分页参数
#     per_page = max(1, min(per_page, 100))
#
#     # 基础查询
#     query = FileRecord.query.options(joinedload(FileRecord.user))
#
#     # --- 搜索条件 ---
#     if keyword:
#         if search_type == 'filename':
#             query = query.filter(FileRecord.filename.ilike(f"%{keyword}%"))
#         elif search_type == 'uploader':
#             query = query.join(FileRecord.user).filter(User.name.ilike(f"%{keyword}%"))
#
#     # --- 状态筛选 ---
#     if status:
#         query = query.filter(FileRecord.status == status)
#
#     # --- 当前用户数据 ---
#     current_user_id = session['user_id']
#     query = query.filter(FileRecord.user_id == current_user_id)
#
#     # --- 排序 + 分页 ---
#     records = query.order_by(FileRecord.uploaded_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
#
#     return render_template(
#         'file.html',
#         records=records,
#         keyword=keyword,
#         search_type=search_type,
#         status=status,
#         per_page=per_page
#     )
#
#     # except Exception as e:
#     #     flash('获取历史记录时出错', 'danger')
#     #     return redirect(url_for('index'))

# 原文件下载


@file_bp.route('/file_record/<int:file_id>', methods=['GET'])
def get_file_record(file_id):
    """根据 file_id 返回文件信息"""
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "请先登录"}), 401

    user_id = session['user_id']

    # 查询文件记录
    rec = FileRecord.query.filter_by(id=file_id, user_id=user_id).first()
    if not rec:
        return jsonify({"success": False, "message": "文件不存在或无权限"}), 404

    # 返回文件信息（只返回前端需要的字段）
    file_info = {
        "id": rec.id,
        "filename": rec.filename,
        "status": rec.status,
        "upload_path": rec.upload_path,
        "file_type": rec.file_type,
        "uploaded_at": rec.uploaded_at.strftime("%Y-%m-%d %H:%M:%S") if rec.uploaded_at else None,
        "log_info": rec.log_info,
    }

    return jsonify({"success": True, "file": file_info})

@file_bp.route('/file/download_original/<int:file_id>')
def download_original(file_id):
    if 'user_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('auth.login'))

    rec = FileRecord.query.get_or_404(file_id)
    path = rec.upload_path

    if not path or not os.path.exists(path):
        abort(404)

    return send_file(
        path,
        as_attachment=True,
        download_name=rec.filename,
    )


# ====================================
# 单个文件下载（中间文件 / 结果文件）
# ====================================
@file_bp.route('/file/download/<int:project_id>/<string:kind>')
def download(project_id, kind):
    """
    下载指定类型的文件：
      kind = '1' -> 中间文件1
      kind = '2' -> 中间文件2
      kind = 'result' -> 结果文件
    """
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"success": False, "message": "项目不存在"}), 404

    # 根据 kind 判断路径
    if kind == '1':
        file_path = project.intermediate_path1
    elif kind == '2':
        file_path = project.intermediate_path2
    elif kind == '3':
        file_path = project.intermediate_path3
    elif kind == 'result':
        file_path = project.result_path
    else:
        return jsonify({"success": False, "message": "无效的文件类型"}), 400

    print(file_path)
    if not file_path or not os.path.exists(file_path):
        return jsonify({"success": False, "message": "文件不存在"}), 404

    filename = os.path.basename(file_path)
    return send_file(file_path, as_attachment=True, download_name=filename)


# ====================================
# 打包下载所有项目文件
# ====================================
@file_bp.route('/file/download_all/<int:project_id>')
def download_all(project_id):
    """
    打包下载项目的所有相关文件：
      包括原始文件、中间文件、结果文件（存在的都会加入）
    """
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"success": False, "message": "项目不存在"}), 404

    # 获取关联的 FileRecord
    file_record = FileRecord.query.get(project.file_record_id)
    files_to_zip = []

    # 原文件
    if file_record and file_record.upload_path and os.path.exists(file_record.upload_path):
        files_to_zip.append((file_record.upload_path, f"原文件_{os.path.basename(file_record.upload_path)}"))

    # 中间结果 1
    if project.intermediate_path1 and os.path.exists(project.intermediate_path1):
        files_to_zip.append((project.intermediate_path1, f"中间文件1_{os.path.basename(project.intermediate_path1)}"))

    # 中间结果 2
    if project.intermediate_path2 and os.path.exists(project.intermediate_path2):
        files_to_zip.append((project.intermediate_path2, f"中间文件2_{os.path.basename(project.intermediate_path2)}"))

    # 中间结果 3
    if project.intermediate_path3 and os.path.exists(project.intermediate_path3):
        files_to_zip.append((project.intermediate_path3, f"中间文件3_{os.path.basename(project.intermediate_path3)}"))

    # 最终结果
    if project.result_path and os.path.exists(project.result_path):
        files_to_zip.append((project.result_path, f"结果文件_{os.path.basename(project.result_path)}"))

    if not files_to_zip:
        return jsonify({"success": False, "message": "没有可下载的文件"}), 404

    # 在内存中创建 ZIP
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path, arc_name in files_to_zip:
            zf.write(file_path, arcname=arc_name)

    memory_file.seek(0)
    zip_filename = f"project_{project.name}_files.zip"

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=zip_filename
    )


@file_bp.route('/delete_file/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    """删除文件记录以及所有依赖该文件的项目"""
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "请先登录"}), 401

    user_id = session['user_id']

    # 查询文件记录
    file_record = FileRecord.query.filter_by(id=file_id, user_id=user_id).first()
    if not file_record:
        return jsonify({"success": False, "message": "文件记录不存在或无权限"}), 404

    # 获取所有依赖该文件的项目
    projects = Project.query.filter_by(file_record_id=file_id, user_id=user_id).all()

    try:
        # 删除项目相关文件夹
        project_folder_root = current_app.config['PROJECT_FOLDER']
        for project in projects:
            project_folder = os.path.join(project_folder_root, f"project_{project.id}")
            if os.path.exists(project_folder):
                shutil.rmtree(project_folder, ignore_errors=True)
            db.session.delete(project)  # 删除数据库中的项目记录

        # 删除原始上传文件
        upload_path = file_record.upload_path
        if upload_path and os.path.exists(upload_path):
            os.remove(upload_path)

        # 删除文件记录
        db.session.delete(file_record)
        db.session.commit()

        return jsonify({"success": True, "message": "文件及相关项目已删除"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": f"删除失败：{str(e)}"}), 500

@file_bp.route('/delete_preview/<int:file_id>')
def delete_preview(file_id):
    """预览删除前的项目关联信息"""
    file_record = FileRecord.query.get(file_id)
    if not file_record:
        return jsonify({"success": False, "message": "文件不存在"})

    # 查找所有关联项目
    projects = Project.query.filter_by(file_record_id=file_id).all()

    result = []
    for p in projects:
        user = User.query.get(p.user_id)
        result.append({
            "id": p.id,
            "name": p.name,
            "status": p.status,
            "user_id": p.user_id,
            "user_name": user.name if user else None,
            "created_at": p.created_at.strftime('%Y-%m-%d %H:%M'),
            "updated_at": p.updated_at.strftime('%Y-%m-%d %H:%M'),
        })

    return jsonify({"success": True, "projects": result})

@file_bp.route("/file/save_markdown/<int:project_id>", methods=["POST"])
def save_markdown(project_id):
    """
    保存 Markdown 内容到项目中间文件（intermediate_path1）
    前端传参: JSON { "content": "Markdown 内容" }
    """
    data = request.get_json()
    if not data or "content" not in data:
        return jsonify({"error": "缺少 content"}), 400

    content = data["content"]

    # 查询项目
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "项目不存在"}), 404

    if not project.intermediate_path1:
        return jsonify({"error": "项目中间文件路径未设置"}), 400

    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(project.intermediate_path1), exist_ok=True)

        # 写入文件（覆盖原有内容）
        with open(project.intermediate_path1, "w", encoding="utf-8") as f:
            f.write(content)

        return jsonify({"success": True, "message": "Markdown 保存成功"})

    except Exception as e:
        print("保存 Markdown 出错:", e)
        return jsonify({"error": "服务器内部错误"}), 500

@file_bp.route('/preview/<int:file_id>')
def preview_file(file_id):
    """
    预览 PDF 文件（在线显示，不下载）
    """
    record = FileRecord.query.get_or_404(file_id)

    if not os.path.exists(record.upload_path):
        abort(404, description="文件不存在")

    # 检查是否为 PDF 类型
    if not record.filename.lower().endswith('.pdf'):
        abort(400, description="当前仅支持 PDF 文件预览")

    # 在线显示 PDF（设置 Content-Disposition）
    return send_file(
        record.upload_path,
        mimetype='application/pdf',
        as_attachment=False
    )


@file_bp.route('/raw/<int:file_id>')
def raw_file(file_id):
    """原始文件下载/访问接口"""
    file_record = FileRecord.query.get_or_404(file_id)
    file_path = file_record.upload_path

    if not os.path.exists(file_path):
        abort(404)

    return send_file(file_path)

