#!/usr/bin/env python3
"""
Evaluate the iDLM paper using DeepBench API
"""

import requests
import json
import time

def main():
    # Read the paper content
    try:
        # Try different encodings
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin1']
        paper_content = None

        for encoding in encodings:
            try:
                with open('DeepBench/iDLM论文.pdf', 'r', encoding=encoding) as f:
                    paper_content = f.read()
                print(f"Successfully read paper content with {encoding} encoding: {len(paper_content)} characters")
                break
            except UnicodeDecodeError:
                continue

        if paper_content is None:
            print("Could not read file with any encoding, trying PyPDF2...")
            try:
                import PyPDF2
                with open('DeepBench/iDLM论文.pdf', 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    paper_content = ""
                    for page in pdf_reader.pages:
                        paper_content += page.extract_text()
                print(f"Successfully extracted text from PDF: {len(paper_content)} characters")
            except Exception as pdf_e:
                print(f"Error reading PDF: {pdf_e}")
                return

    except Exception as e:
        print(f"Error reading paper: {e}")
        return

    # Prepare evaluation request
    evaluation_data = {
        'content': paper_content[:10000],  # Limit content length for API
        'content_type': 'paper',
        'task_requirements': [
            '分析电解铝生产热平衡控制的关键问题',
            '提出智能控制系统的技术方案',
            '评估控制效果和经济效益',
            '探讨未来发展方向和挑战'
        ],
        'reference_urls': [
            'https://www.sciencedirect.com/',
            'https://www.spie.org/',
            'https://iopscience.iop.org/'
        ]
    }

    # Send evaluation request
    try:
        print("Sending evaluation request to DeepBench API...")
        response = requests.post('http://localhost:8001/evaluate/combined', json=evaluation_data)
        print(f'Status Code: {response.status_code}')

        if response.status_code == 200:
            result = response.json()
            evaluation_id = result['evaluation_id']
            print(f'Evaluation ID: {evaluation_id}')
            print(f'Status: {result["status"]}')

            # Wait for evaluation to complete
            print("Waiting for evaluation to complete...")
            max_attempts = 30  # Wait up to 30 attempts
            attempt = 0

            while attempt < max_attempts:
                time.sleep(2)  # Wait 2 seconds between checks

                # Get evaluation results
                result_response = requests.get(f'http://localhost:8001/evaluation/{evaluation_id}')
                if result_response.status_code == 200:
                    evaluation_result = result_response.json()
                    status = evaluation_result.get("status", "unknown")

                    if status == "completed":
                        print('\n=== EVALUATION RESULTS ===')
                        print(f'Status: {status}')

                        if 'race_score' in evaluation_result:
                            race = evaluation_result['race_score']
                            print(f'\nRACE Score: {race.get("overall_score", "N/A")}/10')
                            print(f'Comprehensiveness: {race.get("comprehensiveness", {}).get("overall_score", "N/A")}')
                            print(f'Insight/Depth: {race.get("insight_depth", {}).get("overall_score", "N/A")}')
                            print(f'Instruction Following: {race.get("instruction_following", {}).get("overall_score", "N/A")}')
                            print(f'Readability: {race.get("readability", {}).get("overall_score", "N/A")}')

                            # Show summary
                            if 'summary' in race:
                                print(f'\nRACE Summary: {race["summary"][:200]}...')

                        if 'fact_score' in evaluation_result:
                            fact = evaluation_result['fact_score']
                            print(f'\nFACT Score: {fact.get("overall_score", "N/A")}/10')
                            metrics = fact.get('citation_metrics', {})
                            print(f'Citation Accuracy: {metrics.get("citation_accuracy", 0):.1%}')
                            print(f'Average Support Strength: {metrics.get("average_support_strength", 0):.2f}')

                            # Show summary
                            if 'summary' in fact:
                                print(f'\nFACT Summary: {fact["summary"][:200]}...')

                        if 'combined_score' in evaluation_result:
                            print(f'\nCombined Score: {evaluation_result["combined_score"]}/10')

                        print(f'\nProcessing Time: {evaluation_result.get("processing_time", "N/A")} seconds')
                        break

                    elif status == "failed":
                        print(f'Evaluation failed: {evaluation_result.get("error_message", "Unknown error")}')
                        break
                    else:
                        print(f'Evaluation status: {status} (attempt {attempt + 1}/{max_attempts})')
                        attempt += 1
                else:
                    print(f'Failed to get results: {result_response.status_code}')
                    break

            if attempt >= max_attempts:
                print("Evaluation timed out")

        else:
            print(f'Evaluation request failed: {response.status_code}')
            print(response.text)

    except Exception as e:
        print(f'Error: {str(e)}')

if __name__ == "__main__":
    main()
