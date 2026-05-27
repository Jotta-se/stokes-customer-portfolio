import subprocess
import sys
import time
import os

def check_preconditions(expected_files):
    for filepath in expected_files:
        if not os.path.exists(filepath):
            return False, f"Arquivo não encontrado: {filepath}"
        if os.path.getsize(filepath) == 0:
            return False, f"Arquivo vazio: {filepath}"
    return True, ""

def run_step(step_script, expected_inputs):
    print(f"\n{'='*50}")
    print(f"Iniciando {step_script}...")
    print(f"{'='*50}")
    
    # Validação de pré-condições
    ok, error_msg = check_preconditions(expected_inputs)
    if not ok:
        print(f"\n[FALHA NA PRÉ-CONDIÇÃO] {step_script}: {error_msg}")
        sys.exit(1)
        
    start_time = time.time()
    
    try:
        # Executa o script e redireciona a saída para o terminal atual
        result = subprocess.run(
            [sys.executable, step_script],
            check=True,
            text=True
        )
        elapsed_time = time.time() - start_time
        print(f"\n[SUCESSO] {step_script} concluído em {elapsed_time:.2f} segundos.")
    except subprocess.CalledProcessError as e:
        print(f"\n[ERRO] A execução de {step_script} falhou com o código de saída {e.returncode}.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERRO INESPERADO] ao tentar executar {step_script}: {e}")
        sys.exit(1)

def main():
    steps = [
        {"script": "step_01.py", "inputs": ["input/Year_2009-2010_online_retail_II.csv", "input/Year_2010-2011_online_retail_II.csv"]},
        {"script": "step_02.py", "inputs": ["output/base_step_01.csv"]},
        {"script": "step_03.py", "inputs": ["output/base_step_02.csv"]},
        {"script": "step_04.py", "inputs": ["output/base_step_03.csv"]},
        {"script": "step_05.py", "inputs": ["output/base_step_04.csv"]},
        {"script": "step_06.py", "inputs": ["output/base_step_05.csv"]},
        {"script": "step_07.py", "inputs": ["output/base_step_06.csv"]},
        {"script": "step_08.py", "inputs": ["output/base_step_07.csv"]},
        {"script": "step_09.py", "inputs": ["output/base_step_08.csv"]},
        {"script": "step_10.py", "inputs": ["output/base_step_09.csv"]},
        {"script": "step_11.py", "inputs": ["output/base_step_10.csv"]},
        {"script": "step_12.py", "inputs": ["output/base_step_11.csv"]},
        {"script": "step_13.py", "inputs": ["output/base_step_11.csv", "output/variaveis_aptas.txt", "output/base_step_06.csv"]}
    ]
    
    print("Iniciando orquestração dos passos (STEP 01 ao STEP 13)...\n")
    total_start_time = time.time()
    
    for step in steps:
        run_step(step["script"], step["inputs"])
        
    total_elapsed_time = time.time() - total_start_time
    print(f"\n{'='*50}")
    print(f"Todos os scripts foram executados com sucesso!")
    print(f"Tempo total de execução: {total_elapsed_time:.2f} segundos.")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
