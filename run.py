import shutil
import pytest
import os
import webbrowser
from conf.setting import REPORT_TYPE

if __name__ == '__main__':

    if REPORT_TYPE == 'allure':

        os.makedirs('./report/temp', exist_ok=True)

        # 运行测试并获取退出码
        exit_code = pytest.main([
            '-s', '-v',
            '--alluredir=./report/temp',
            '--clean-alluredir',
            '--junitxml=./report/results.xml',
            './testcase'
        ])

        if os.path.exists('environment.xml'):
        #     shutil.copy('environment.xml', './report/temp/environment.properties')
            shutil.copy('environment.xml', './report/temp')

        # 运行服务查看allure报告
        # os.system(f'allure serve ./report/temp')

        exit(exit_code)

    elif REPORT_TYPE == 'tm':
        os.makedirs('./report/tmreport', exist_ok=True)
        exit_code = pytest.main([
            '-vs',
            '--pytest-tmreport-name=testReport.html',
            '--pytest-tmreport-path=./report/tmreport'
        ])
        # 运行服务查看html报告
        # webbrowser.open_new_tab(os.getcwd() + '/report/tmreport/testReport.html')
        exit(exit_code)
