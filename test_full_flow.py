import requests
import json
import os
import uuid

def test_full_flow():
    # Create a unique session ID for this test
    session_id = str(uuid.uuid4())
    print(f"Testing with session ID: {session_id}")
    
    base_url = "http://localhost:8002"
    
    # Step 1: Upload CV
    print("\n1. Uploading CV...")
    cv_file_path = "sample_cv.pdf"
    
    if not os.path.exists(cv_file_path):
        print(f"ERROR: Sample CV file not found at {cv_file_path}")
        return
    
    with open(cv_file_path, 'rb') as cv_file:
        files = {'file': cv_file}
        data = {'session_id': session_id}
        
        try:
            response = requests.post(f"{base_url}/api/upload-cv", files=files, data=data)
            print(f"CV Upload Status: {response.status_code}")
            if response.status_code == 200:
                print("CV uploaded successfully!")
                print(f"Response: {response.json()}")
            else:
                print(f"CV Upload Error: {response.text}")
        except Exception as e:
            print(f"Error uploading CV: {e}")
            return
    
    # Step 2: Submit job description
    print("\n2. Submitting job description...")
    
    # Read the job description from the sample file
    job_desc_file = "sample_job_description.txt"
    if not os.path.exists(job_desc_file):
        print(f"ERROR: Job description file not found at {job_desc_file}")
        return
    
    with open(job_desc_file, 'r', encoding='utf-8') as f:
        job_description = f.read()
    
    job_data = {
        "job_description": job_description,
        "session_id": session_id
    }
    
    try:
        response = requests.post(f"{base_url}/api/submit-job", 
                                headers={"Content-Type": "application/json"},
                                data=json.dumps(job_data))
        print(f"Job Submission Status: {response.status_code}")
        if response.status_code == 200:
            print("Job description submitted successfully!")
            print(f"Response: {response.json()}")
        else:
            print(f"Job Submission Error: {response.text}")
    except Exception as e:
        print(f"Error submitting job: {e}")
        return
    
    # Step 3: Generate report
    print("\n3. Generating report...")
    
    report_data = {
        "session_id": session_id
    }
    
    try:
        response = requests.post(f"{base_url}/api/generate-report", 
                                headers={"Content-Type": "application/json"},
                                data=json.dumps(report_data))
        print(f"Report Generation Status: {response.status_code}")
        if response.status_code == 200:
            print("Report generated successfully!")
            result = response.json()
            print(f"Report keys: {list(result.keys())}")
            if 'report' in result:
                report = result['report']
                print(f"\nOverall Match Score: {report.get('overall_match_score', {}).get('percentage', 'N/A')}%")
                print(f"Match Explanation: {report.get('overall_match_score', {}).get('explanation', 'N/A')}")
        else:
            print(f"Report Generation Error: {response.text}")
    except Exception as e:
        print(f"Error generating report: {e}")

if __name__ == "__main__":
    print("Testing full CV Analyzer RAG System flow...")
    print("Make sure the server is running on http://localhost:8002")
    test_full_flow()