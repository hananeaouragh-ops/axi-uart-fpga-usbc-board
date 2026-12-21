pipeline {
    agent { label 'linux' }
    options { timeout(time: 10, unit: 'MINUTES') }
    stages {
        stage('Preparation') {
            steps {
                sh '''
                    cd verification_cocotb
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }
        stage('Regression UART et rapports') {
            steps {
                sh '''
                    cd verification_cocotb
                    . .venv/bin/activate
                    bash run.sh
                '''
            }
        }
    }
    post {
        always {
            junit testResults: 'verification_cocotb/results.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'verification_cocotb/run.log,verification_cocotb/results.xml,verification_cocotb/Rapport_Cocotb.xlsx,verification_cocotb/Rapport_Cocotb.docx', allowEmptyArchive: true
        }
    }
}
