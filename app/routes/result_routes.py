from flask import Blueprint, jsonify, send_file
import os

from ..models import Project

result_bp = Blueprint('result', __name__, url_prefix='/result')

def download_file(project, field_name):
    """
    通用文件下载函数
    """
    file_path = getattr(project, field_name, None)

    if not file_path or not os.path.exists(file_path):
        return jsonify({
            "success": False,
            "message": "文件不存在"
        }), 404

    ext = file_path.rsplit('.', 1)[-1].lower()

    if ext == 'pdf':
        mimetype = 'application/pdf'
    elif ext == 'txt':
        mimetype = 'text/plain'
    else:
        mimetype = 'application/json'

    return send_file(
        file_path,
        as_attachment=True,
        download_name=os.path.basename(file_path),
        mimetype=mimetype
    )


# =================== 固定文件 ===================

@result_bp.route('/download/upload/<int:project_id>', methods=['GET'])
def download_upload(project_id):
    project = Project.query.get_or_404(project_id)
    return download_file(project, 'upload_path')


@result_bp.route('/download/new-document/<int:project_id>', methods=['GET'])
def download_new_document(project_id):
    project = Project.query.get_or_404(project_id)
    return download_file(project, 'new_document_path')


@result_bp.route('/download/old-test-case/<int:project_id>', methods=['GET'])
def download_old_test_case(project_id):
    project = Project.query.get_or_404(project_id)
    return download_file(project, 'old_test_case_path')


# =================== 中间结果 ===================

@result_bp.route('/download/intermediate/<int:project_id>/<int:index>', methods=['GET'])
def download_intermediate(project_id, index):
    """
    下载 intermediate_path1 ~ intermediate_path6
    """
    if index < 1 or index > 6:
        return jsonify({
            "success": False,
            "message": "index 必须在 1~6 之间"
        }), 400

    project = Project.query.get_or_404(project_id)
    field_name = f'intermediate_path{index}'
    return download_file(project, field_name)


# =================== 最终结果 ===================

@result_bp.route('/download/result/<int:project_id>', methods=['GET'])
def download_result(project_id):
    project = Project.query.get_or_404(project_id)
    return download_file(project, 'result_path')