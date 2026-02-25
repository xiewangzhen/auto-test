import jsonpath
import requests
import urllib3
from utils.recordlog import logs
from utils.file_ops.readyaml import YamlHandler  # 引入 YamlHandler 用于存 Cookie
from conf.operationConfig import OperationConfig
from conf.setting import refresh_path

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class RestClient:
    def __init__(self):
        # 使用 Session 自动管理 Cookie（内存级）
        self.session = requests.Session()

    def request(self, method, url, **kwargs):
        method = method.upper()
        logs.info(f"请求 -> {method} {url}")

        try:
            # 发送请求
            response = self.session.request(
                method=method,
                url=url,
                verify=False,
                **kwargs
            )

            # token过期后刷新
            if(response.status_code == 401):

                host = OperationConfig().get_section_for_data('api_envi', 'host').rstrip('/')
                path = refresh_path.lstrip('/')
                refresh_url = f"{host}/{path}"
                refresh_response = self.session.request(method='POST', url=refresh_url, verify=False)
                if refresh_response.status_code != 200:
                    logs.error(f"token刷新失败")
                    return response

                tokens = jsonpath.jsonpath(refresh_response.json(), '..token')
                if not tokens:
                    logs.error(f"刷新响应中没有找到token")
                    return response
                token = tokens[0]
                if 'headers' not in kwargs:
                    kwargs['headers'] = {}
                kwargs['headers']['Authorization'] = token
                YamlHandler.write_extract({'token': token})

                if refresh_response.cookies:
                    cookie_dict = requests.utils.dict_from_cookiejar(refresh_response.cookies)
                    # 存入变量池，key 建议固定为 "Cookie" 或拆分存储
                    YamlHandler.write_extract({"Cookie": cookie_dict})
                    logs.info(f"捕获并保存 Cookie: {cookie_dict}")

                response = self.session.request(
                    method=method,
                    url=url,
                    verify=False,
                    **kwargs
                )

            # 如果产生了新 Cookie，同步写入 extract.yaml
            # 这样后续接口既可以靠 Session 自动带 Cookie，也可以通过 ${Cookie} 显式获取
            if response.cookies:
                cookie_dict = requests.utils.dict_from_cookiejar(response.cookies)
                # 存入变量池，key 建议固定为 "Cookie" 或拆分存储
                YamlHandler.write_extract({"Cookie": cookie_dict})
                logs.info(f"捕获并保存 Cookie: {cookie_dict}")

            logs.info(f"响应 -> {response.status_code} ({response.elapsed.total_seconds()}s)")
            return response

        except Exception as e:
            logs.error(f"请求异常: {e}")
            raise e


