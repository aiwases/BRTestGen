import requests
import json
import os
from time import perf_counter


def create_task_logger(task_name):
    start_time = perf_counter()

    def log(message):
        elapsed = perf_counter() - start_time
        return f"[{task_name}][{elapsed:.2f}s] {message}"

    return log

def task1(text_path, project_folder):
    log = create_task_logger("任务1")
    log_lines = [log("开始处理输入文件")]
    status = 'success'

    try:
        # 读取text内容
        # if not os.path.exists(text_path):
        #     raise FileNotFoundError(f"找不到输入文件：{text_path}")
        #
        # with open(text_path, "r", encoding="utf-8") as f:
        #     document_text = f.read()
        # print(document_text)
        # 发送POST请求
        url = "http://219.228.60.68:9091/preprocess"
        payload = {
                    "data":{
                        "fileType":"0",
                    "fileData":"https://docs.static.szse.cn/www/lawrules/rule/allrules/bussiness/W020220127631859244722.pdf"
                    }
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,600))

        # 检查响应
        if response.status_code != 200:
            log_lines.append(log(f"接口返回状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            status = 'failed'
            raise RuntimeError(f"接口返回错误状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 接口内部错误
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口内部返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出JSON文件
        intermediate_path1 = os.path.join(project_folder, "preprocess_file.json")
        with open(intermediate_path1, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path1}"))

        return intermediate_path1, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status


def task2(intermediate_path1, project_folder):
    log = create_task_logger("任务2")
    log_lines = [log("开始规则筛选")]
    status = 'success'

    try:
        # 读取markdown内容
        if not os.path.exists(intermediate_path1):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path1}")

        with open(intermediate_path1, "r", encoding="utf-8") as f:
            preprocess_file = json.load(f)
        # print(document_text)
        # 发送POST请求
        url = "http://219.228.60.68:9091//rule_filter"
        payload = {
                    "data":preprocess_file["sci_data"]
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,600))

        # 检查响应
        if response.status_code != 200:
            log_lines.append(log(f"接口返回状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            status = 'failed'
            raise RuntimeError(f"接口返回错误状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 接口内部错误
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口内部返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出JSON文件
        intermediate_path2 = os.path.join(project_folder, "rule_filter_file.json")
        with open(intermediate_path2, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path2}"))

        return intermediate_path2, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status

def task3(intermediate_path2, project_folder):
    log = create_task_logger("任务3")
    log_lines = [log("规则元素抽取")]
    status = 'success'

    try:
        # 检查输入文件
        if not os.path.exists(intermediate_path2):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path2}")

        # 读取 organized_document 内容
        with open(intermediate_path2, "r", encoding="utf-8") as f:
            rule_filter_file = json.load(f)

        # 发送 POST 请求
        url = "http://219.228.60.68:9091/rule_element_extraction"
        payload = {
                    "data":rule_filter_file
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,6000))

        # 检查HTTP状态码
        if response.status_code != 200:
            status = 'failed'
            log_lines.append(log(f"HTTP状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            raise RuntimeError(f"接口返回HTTP状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 检查接口返回内容
        if status_code != 200 or not isinstance(data_field, list):
            log_lines.append(log(f"接口返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出结果
        intermediate_path3 = os.path.join(project_folder, "rule_element_extraction_file.json")
        with open(intermediate_path3, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path3}"))

        return intermediate_path3, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status

def task4(intermediate_path1, intermediate_path3, project_folder):
    log = create_task_logger("任务4")
    log_lines = [log("规则合成（R1生成）")]
    status = 'success'

    try:
        # 检查输入文件
        if not os.path.exists(intermediate_path3):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path3}")

        with open(intermediate_path3, "r", encoding="utf-8") as f:
            rule_element_extraction_file = json.load(f)

        if not os.path.exists(intermediate_path1):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path1}")

        with open(intermediate_path1, "r", encoding="utf-8") as f:
            preprocess_file = json.load(f)

        # 发送 POST 请求
        url = "http://219.228.60.68:9091/rule_assembly"
        payload = {
                    "data":{
                        "tco_data":rule_element_extraction_file,
                        "setting":preprocess_file["setting"]
                    }
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,6000))

        # 检查HTTP状态码
        if response.status_code != 200:
            status = 'failed'
            log_lines.append(log(f"HTTP状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            raise RuntimeError(f"接口返回HTTP状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 检查接口返回内容
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出结果
        intermediate_path4 = os.path.join(project_folder, "rule_assembly_file.json")
        with open(intermediate_path4, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path4}"))

        return intermediate_path4, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status

def task5(intermediate_path4, project_folder):
    log = create_task_logger("任务5")
    log_lines = [log("测试场景生成步骤1：可操作化规则")]
    status = 'success'

    try:
        # 检查输入文件
        if not os.path.exists(intermediate_path4):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path4}")

        with open(intermediate_path4, "r", encoding="utf-8") as f:
            rule_assembly_file = json.load(f)

        # 发送 POST 请求
        url = "http://219.228.60.68:9091/r1_to_r2"
        payload = {
                    "data":rule_assembly_file
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,6000))

        # 检查HTTP状态码
        if response.status_code != 200:
            status = 'failed'
            log_lines.append(log(f"HTTP状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            raise RuntimeError(f"接口返回HTTP状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 检查接口返回内容
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出结果
        intermediate_path5 = os.path.join(project_folder, "r1_to_r2_file.json")
        with open(intermediate_path5, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path5}"))

        return intermediate_path5, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status


def task6(intermediate_path5, project_folder):
    log = create_task_logger("任务6")
    log_lines = [log("测试场景生成步骤2：挖掘规则间的联系")]
    status = 'success'

    try:
        # 检查输入文件
        if not os.path.exists(intermediate_path5):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path5}")

        with open(intermediate_path5, "r", encoding="utf-8") as f:
            r1_to_r2_file = json.load(f)

        # 发送 POST 请求
        url = "http://219.228.60.68:9091/r2_to_r3"
        payload = {
                    "data":r1_to_r2_file
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,6000))

        # 检查HTTP状态码
        if response.status_code != 200:
            status = 'failed'
            log_lines.append(log(f"HTTP状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            raise RuntimeError(f"接口返回HTTP状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 检查接口返回内容
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出结果
        intermediate_path6 = os.path.join(project_folder, "r2_to_r3_file.json")
        with open(intermediate_path6, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {intermediate_path6}"))

        return intermediate_path6, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status

def task7(intermediate_path6, project_folder):
    log = create_task_logger("任务7")
    log_lines = [log("测试场景生成步骤2：挖掘规则间的联系")]
    status = 'success'

    try:
        # 检查输入文件
        if not os.path.exists(intermediate_path6):
            raise FileNotFoundError(f"找不到输入文件：{intermediate_path6}")

        with open(intermediate_path6, "r", encoding="utf-8") as f:
            r2_to_r3_file = json.load(f)

        # 发送 POST 请求
        url = "http://219.228.60.68:9091/testcase"
        payload = {
                    "data":r2_to_r3_file
                }

        log_lines.append(log(f"正在请求接口: {url}"))
        response = requests.post(url, json=payload, timeout=(30,6000))

        # 检查HTTP状态码
        if response.status_code != 200:
            status = 'failed'
            log_lines.append(log(f"HTTP状态码异常: {response.status_code}"))
            log_lines.append(log(f"响应体: {response.text}"))
            raise RuntimeError(f"接口返回HTTP状态码 {response.status_code}")

        resp_json = response.json()
        status_code = resp_json.get("code")
        data_field = resp_json.get("data")
        msg = resp_json.get("msg")

        # 检查接口返回内容
        if status_code != 200 or not data_field:
            log_lines.append(log(f"接口返回异常: status_code={status_code}"))
            log_lines.append(log(f"data={data_field}"))
            raise ValueError("接口返回内容异常或为空")

        # 保存输出结果
        testcase_path = os.path.join(project_folder, "testcase_file.json")
        with open(testcase_path, "w", encoding="utf-8") as f:
            json.dump(data_field, f, ensure_ascii=False, indent=2)

        log_lines.append(log(f"已生成中间文件: {testcase_path}"))

        return testcase_path, log_lines, status

    except Exception as e:
        log_lines.append(log(f"发生错误: {str(e)}"))
        status = 'failed'
        return None, log_lines, status

if __name__ == '__main__':
    intermediate_path1, log_lines1, status = task1("","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path1)
    print(log_lines1)
    print(status)
    intermediate_path2, log_lines2, status = task2("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/preprocess_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path2)
    print(log_lines2)
    print(status)
    intermediate_path3, log_lines3, status = task3("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/rule_filter_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path3)
    print(log_lines3)
    print(status)
    intermediate_path4, log_lines4, status = task4("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/preprocess_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/rule_element_extraction_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path4)
    print(log_lines4)
    print(status)
    intermediate_path5, log_lines5, status = task5("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/rule_assembly_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path5)
    print(log_lines5)
    print(status)
    intermediate_path6, log_lines6, status = task6("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/r1_to_r2_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(intermediate_path6)
    print(log_lines6)
    print(status)
    testcase_path, log_lines, status = task7("D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test/r2_to_r3_file.json","D:/projects/pythonProjects/ECNUProject/zhengquan_flask_vue/app/projects_test")
    print(testcase_path)
    print(log_lines)
    print(status)