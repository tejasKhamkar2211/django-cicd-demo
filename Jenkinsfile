
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(
            numToKeepStr: '20',
            artifactNumToKeepStr: '10'
        ))
        skipDefaultCheckout(true)
    }

    environment {
        REPO_URL = 'https://github.com/tejasKhamkar2211/django-cicd-demo.git'
        TARGET_BRANCH = 'feature/task-api'
        VENV = '.venv'
        PYTHONDONTWRITEBYTECODE = '1'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {

        stage('Checkout Source Code') {
            steps {
                echo 'Checking out application source from GitHub'

                checkout([
                    $class: 'GitSCM',
                    branches: [[
                        name: "*/${TARGET_BRANCH}"
                    ]],
                    doGenerateSubmoduleConfigurations: false,
                    extensions: [
                        [$class: 'CleanBeforeCheckout'],
                        [
                            $class: 'CloneOption',
                            shallow: true,
                            depth: 1,
                            noTags: false,
                            timeout: 10
                        ]
                    ],
                    userRemoteConfigs: [[
                        url: "${REPO_URL}"
                    ]]
                ])

                sh '''
                    echo "Repository:"
                    git remote get-url origin

                    echo "Branch:"
                    git branch --show-current

                    echo "Commit:"
                    git log -1 --oneline
                '''
            }
        }

        stage('Verify Source') {
            steps {
                script {
                    def branch = sh(
                        script: 'git branch --show-current',
                        returnStdout: true
                    ).trim()

                    if (branch != env.TARGET_BRANCH) {
                        error("Expected ${env.TARGET_BRANCH}, got ${branch}")
                    }
                }

                echo 'Source code verification successful'
            }
        }

        stage('Setup Python Environment') {
            steps {
                sh '''
                    python3 --version

                    rm -rf ${VENV}

                    python3 -m venv ${VENV}

                    ${VENV}/bin/python -m pip install --upgrade pip
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    ${VENV}/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Django System Check') {
            steps {
                sh '''
                    ${VENV}/bin/python manage.py check
                '''
            }
        }

        stage('Run Unit and API Tests') {
            steps {
                sh '''
                    ${VENV}/bin/python manage.py test tests --verbosity=2
                '''
            }
        }
    }

    post {
        success {
            echo 'CI SUCCESS: All Django checks and tests passed.'
        }

        failure {
            echo 'CI FAILED: Please inspect the failed pipeline stage.'
        }

        always {
            echo "Build Number: ${BUILD_NUMBER}"
            echo "Build Result: ${currentBuild.currentResult}"
            echo 'CI pipeline execution completed.'
        }
    }
}
