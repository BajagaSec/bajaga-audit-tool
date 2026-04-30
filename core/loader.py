import os

def load_contracts(path):
    sol_files = []

    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith(".sol"):
                sol_files.append(os.path.join(root, file))

    return sol_files