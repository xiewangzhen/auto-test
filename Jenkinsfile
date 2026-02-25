// Jenkinsfile
pipeline {
    agent any

    stages {
        stage('构建测试镜像') {
            steps {
                sh 'docker build -t api-test .'
            }
        }

        stage('运行测试') {
            steps {
                // 创建本地报告目录
                sh 'mkdir -p ${WORKSPACE}/report'

                // 运行容器并挂载报告目录
                sh '''
                    docker run --rm \
                      -e REPORT_TYPE=allure \
                      -v ${WORKSPACE}/report:/app/report \
                      api-test
                '''
            }
        }

        stage('推送报告到github仓库') {
            steps {
                script {
                    withCredentials([string(credentialsId: 'GITHUB_PUBLIC_TOKEN', variable: 'GIT_TOKEN')]) {
                        sh '''
                            REPORT_DIR="test-reports"

                            # 1. 确保目录存在
                            mkdir -p "$REPORT_DIR"

                            # 2. 初始化或更新 Git 仓库
                            if [ -d "$REPORT_DIR/.git" ]; then
                                echo "使用存在的仓库"
                                cd "$REPORT_DIR"
                                git fetch origin
                                git reset --hard origin/main
                            else
                                echo "重新拉取仓库"
                                cd "$REPORT_DIR"
                                git init
                                git remote add origin https://github.com/xiewangzhen/allure-report.git
                                git fetch origin
                                git checkout -f main || git checkout -b main --track origin/main
                            fi

                            # 3. 回到上级，复制报告（确保 allure-report 存在）
                            cd ..
                            if [ ! -d "allure-report" ]; then
                                echo "Allure report not found!"
                                exit 1
                            fi
                            cp -r allure-report/* "$REPORT_DIR/"

                            # 4. 提交推送
                            cd "$REPORT_DIR"
                            git config user.name "Jenkins"
                            git config user.email "3179843540@qq.com"
                            git add .
                            if ! git diff --cached --quiet; then
                                git commit -m "Report: Build ${BUILD_NUMBER}"
                                git push https://${GIT_TOKEN}@github.com/xiewangzhen/allure-report.git HEAD:main
                                echo "推送成功"
                            else
                                echo "没有改变"
                            fi
                        '''
                    }
                }
            }
        }
    }


    post {
        always {
            // 发布 Allure 报告
            allure results: [[path: 'report/temp']]

            // 发布 JUnit 报告（用于 Jenkins 测试趋势图）
            junit 'report/results.xml'
        }
    }
}