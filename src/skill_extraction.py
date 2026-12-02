"""Recognize canonical skills and common aliases using boundary-aware regex."""
import re

SKILLS = set('python|java|c++|c|c#|sql|html|css|javascript|typescript|machine learning|deep learning|nlp|data analysis|pandas|numpy|scikit-learn|tensorflow|pytorch|excel|power bi|tableau|git|github|linux|aws|azure|docker|flask|django|fastapi|react|node.js|mongodb|postgresql|mysql|kubernetes|communication|problem solving|teamwork|arduino|esp32|stm32|embedded systems|iot|robotics|matlab|simulink|rtos|uart|spi|i2c|pcb design|verilog|vhdl|fpga|autocad|revit|staad.pro|surveying|quantity surveying|estimation|project management|solidworks|fusion 360|data visualization|statistics|computer vision|networking|cybersecurity|testing|rest api|raspberry pi|sensors|microcontrollers|digital signal processing|signal processing|cloud computing|generative ai|prompt engineering'.split('|'))
SKILLS.update(['airflow', 'arduino', 'autocad', 'automation', 'aws', 'azure', 'bim', 'business analysis', 'c', 'c++', 'cad', 'civil engineering', 'communication', 'computer vision', 'control systems', 'cost estimation', 'css', 'cybersecurity', 'dart', 'data analysis', 'data visualization', 'database administration', 'deep learning', 'digital electronics', 'digital signal processing', 'django', 'docker', 'electrical engineering', 'electronics', 'embedded systems', 'esp32', 'estimation', 'etabs', 'excel', 'fastapi', 'flask', 'flutter', 'fpga', 'fusion 360', 'generative ai', 'gis', 'git', 'html', 'i2c', 'iam', 'iot', 'java', 'javascript', 'jenkins', 'kotlin', 'kubernetes', 'linux', 'machine learning', 'matlab', 'mechanical design', 'microcontrollers', 'mongodb', 'monitoring', 'mqtt', 'mysql', 'navisworks', 'networking', 'nlp', 'node.js', 'numpy', 'opencv', 'pandas', 'pcb design', 'planning', 'plc', 'postgresql', 'power bi', 'power systems', 'problem solving', 'project management', 'prompt engineering', 'python', 'pytorch', 'qgis', 'quantity surveying', 'rag', 'react', 'research', 'rest api', 'revit', 'rf engineering', 'robotics', 'ros', 'routing', 'rtos', 'scada', 'scikit-learn', 'selenium', 'sensors', 'siem', 'signal processing', 'simulink', 'site supervision', 'solidworks', 'spark', 'spi', 'spring boot', 'sql', 'staad.pro', 'statistics', 'stm32', 'structural analysis', 'surveying', 'switching', 'systemverilog', 'tableau', 'tcp/ip', 'teamwork', 'telecommunications', 'tensorflow', 'terraform', 'testing', 'transformers', 'typescript', 'uart', 'verilog', 'vhdl'])
ALIASES = { 'nlp': ['natural language processing'], 'iot': ['internet of things'], 'scikit-learn': ['sklearn', 'scikit learn'], 'c++': ['cpp'], 'c#': ['c sharp'], 'javascript': ['js'], 'rtos': ['real-time operating system'], 'aws': ['amazon web services'], 'excel': ['ms excel', 'microsoft excel'], 'machine learning': ['ml'], 'deep learning': ['deep-learning'], 'problem solving': ['problem-solving'], 'matlab': ['mat lab'] }

def extract_skills(text: str) -> list[str]:
    found = set()
    for skill in SKILLS:
        for alias in [skill, *ALIASES.get(skill, [])]:
            pattern = r'(?<![\w+#])' + re.escape(alias) + r'(?![\w+#])'
            # Avoid counting C in C-suite or ordinary lowercase prose.
            if skill == 'c':
                pattern = r'(?<![\w+#])C(?![\w+#-])'
                match = re.search(pattern, text)
            else:
                match = re.search(pattern, text, re.I)
            if match:
                found.add(skill)
                break
    return sorted(found)
