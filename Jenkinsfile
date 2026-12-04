pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/lxvxs833/cicd-demo-app.git', description: 'URL собственного Fork')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Ветка для Checkout')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Запускать ли тесты')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Разрешать ли локальный деплой')
        string(name: 'APP_PORT', defaultValue: '18080', description: 'Порт хоста для приложения')
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                script {
                    try {
                        git url: params.REPO_URL, branch: params.GIT_BRANCH
                    } catch (err) {
                        error("CHECKOUT ERROR: не удалось получить ветку '${params.GIT_BRANCH}' из ${params.REPO_URL}")
                    }
                    env.FULL_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.IMAGE = "student-app:${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                }
                echo "Commit SHA: ${env.FULL_SHA}"
                echo "Branch: ${params.GIT_BRANCH}"
                echo "BUILD_NUMBER: ${env.BUILD_NUMBER}"
                sh '''
                    echo "commit=$FULL_SHA" > build-info.txt
                    echo "branch=$GIT_BRANCH" >> build-info.txt
                    echo "build_number=$BUILD_NUMBER" >> build-info.txt
                '''
            }
        }

        stage('Validate') {
            steps {
                script {
                    def files = ['Dockerfile', '.dockerignore', 'Jenkinsfile', 'ansible/deploy.yml', 'src/app.py', 'src/calculator.py', 'requirements.txt']
                    for (f in files) {
                        if (!fileExists(f)) {
                            error("VALIDATE ERROR: нет обязательного файла ${f}")
                        }
                    }
                    if (!params.REPO_URL.trim() || !params.GIT_BRANCH.trim()) {
                        error('VALIDATE ERROR: REPO_URL и GIT_BRANCH не должны быть пустыми')
                    }
                    if (!(params.APP_PORT ==~ /\d+/) || params.APP_PORT.toInteger() < 1024 || params.APP_PORT.toInteger() > 65535) {
                        error("VALIDATE ERROR: APP_PORT=${params.APP_PORT} должен быть целым числом от 1024 до 65535")
                    }
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('VALIDATE ERROR: DEPLOY=true запрещён при RUN_TESTS=false (деплой без тестов не допускается)')
                    }
                    echo 'Validate: все проверки пройдены'
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -q -r requirements.txt flake8 coverage
                    mkdir -p reports
                    .venv/bin/flake8 src tests --tee --output-file=reports/flake8.txt || { echo "LINT ERROR: flake8 нашёл ошибки (список выше)"; exit 1; }
                    echo "Lint: ошибок нет"
                '''
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh '''
                    if ! .venv/bin/coverage run -m unittest discover -s tests -v > reports/unittest.txt 2>&1; then
                        cat reports/unittest.txt
                        echo "TEST ERROR: unit-тесты не прошли, Build и Deploy не выполняются"
                        exit 1
                    fi
                    cat reports/unittest.txt
                    .venv/bin/coverage xml -o coverage.xml
                    .venv/bin/coverage report | tee reports/coverage.txt
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh '''
                    docker build -t "$IMAGE" .
                    echo "image=$IMAGE" >> build-info.txt
                    echo "Собран образ: $IMAGE"
                    cat build-info.txt
                '''
            }
        }

        stage('Deploy') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    ansible-playbook ansible/deploy.yml -e image=$IMAGE -e app_port=$APP_PORT || { echo "DEPLOY ERROR: Ansible не смог развернуть контейнер (причина выше)"; exit 1; }
                '''
            }
        }

        stage('Verify') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    RESPONSE=$(curl --fail --silent --show-error --retry 5 --retry-connrefused http://127.0.0.1:$APP_PORT/health) || { echo "VERIFY ERROR: /health не отвечает 200"; exit 1; }
                    echo "Ответ /health: $RESPONSE"
                    echo "$RESPONSE" | grep -q '"status": "ok"' || { echo "VERIFY ERROR: неверный JSON"; exit 1; }
                    docker ps --filter name=student-app
                '''
            }
        }
    }

    post {
        always {
            echo "ИТОГОВЫЙ СТАТУС PIPELINE: ${currentBuild.currentResult}"
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml, reports/*', allowEmptyArchive: true
        }
    }
}
