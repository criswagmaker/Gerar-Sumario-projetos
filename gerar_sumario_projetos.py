import os
import argparse
from datetime import datetime
import sys

# --- Configurações de Exclusão ---
DEFAULT_EXCLUDE_DIRS = {
    ".git", "__pycache__", "venv", ".venv", "env", "node_modules",
    "build", "dist", "target", "*.egg-info", ".vscode", ".idea",
    ".DS_Store", "Thumbs.db", "data"
}

DEFAULT_EXCLUDE_EXTENSIONS = { # Extensões para ignorar completamente (nem listar o nome) na seção de CONTEÚDO
    ".pyc", ".pyo", ".log", ".swp", ".swo", ".tmp", ".bak",
    ".exe", ".dll", ".so", ".o", ".a", ".lib", # Binários comuns
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".ico", # Imagens
    ".mp3", ".wav", ".ogg", ".mp4", ".avi", ".mov", ".mkv", # Mídia
    ".zip", ".tar", ".gz", ".rar", ".7z", # Compactados
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", # Documentos binários
}

DEFAULT_EXCLUDE_FILES = { # Nomes de arquivos específicos para ignorar completamente na seção de CONTEÚDO
    ".env", "package.json", "package-lock.json"
}

# --- Configurações para Inclusão de Conteúdo ---
# Extensões de arquivo cujo conteúdo será incluído no sumário
TEXT_FILE_EXTENSIONS = {
    ".py", ".js", ".java", ".c", ".cpp", ".h", ".cs", ".go", ".rb", ".php",
    ".html", ".css", ".scss", ".less", ".xml", ".json", ".yaml", ".yml",
    ".ini", ".cfg", ".conf", ".sh", ".bat", ".ps1", ".md", ".txt", ".rst",
    ".sql", ".r", ".swift", ".kt", ".kts", ".scala", ".pl", ".pm", ".tcl",
    ".lua", ".dart", ".ts", ".tsx", ".vue", ".jsx", ".svelte",
    ".gitignore", ".gitattributes", ".dockerignore", ".npmrc", ".yarnrc",
}
# Nomes de arquivos específicos cujo conteúdo será incluído (mesmo sem extensão comum)
TEXT_FILENAMES = {
    "Dockerfile", "Makefile", "Jenkinsfile", "Vagrantfile", "Procfile",
    "LICENSE", "requirements.txt", "Pipfile", "Pipfile.lock", "Gemfile",
    "Gemfile.lock", "yarn.lock", "package.json", "README.md"
}

def list_directory_structure(target_path, exclude_dirs, indent_char="    "):
    """
    Gera uma string representando a estrutura de arquivos e pastas, listando
    TODOS os arquivos e diretórios, sem ler conteúdo e ignorando apenas
    os diretórios da lista de exclusão.
    """
    output_lines = []
    base_dir_name = os.path.basename(os.path.abspath(target_path))
    output_lines.append(f"RAIZ DA ESTRUTURA: {base_dir_name}/\n")

    for root, dirs, files in os.walk(target_path, topdown=True):
        # Filtra os diretórios que não devem ser percorridos
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.') and not d.endswith('.egg-info')]
        
        relative_path_from_target = os.path.relpath(root, target_path)
        current_level = relative_path_from_target.count(os.sep) if relative_path_from_target != '.' else 0
        
        current_display_indent = indent_char * current_level
        if relative_path_from_target != '.':
            output_lines.append(f"{current_display_indent}{os.path.basename(root)}/")
        
        item_indent = indent_char * (current_level + 1)

        # Listar subdiretórios
        for d_name in sorted(dirs):
            output_lines.append(f"{item_indent}{d_name}/")

        # Listar TODOS os arquivos, sem filtros de exclusão de arquivo/extensão
        for f_name in sorted(files):
            output_lines.append(f"{item_indent}{f_name}")
            
    return "\n".join(output_lines)


def get_directory_content_and_structure(target_path, exclude_dirs, exclude_extensions_completely, exclude_files_completely, indent_char="    "):
    """
    Gera uma string representando a estrutura de arquivos e pastas do diretório alvo,
    incluindo o conteúdo de arquivos textuais.
    """
    output_lines = []
    base_dir_name = os.path.basename(target_path)
    output_lines.append(f"RAIZ DO SUMÁRIO: {base_dir_name}/\n")

    for root, dirs, files in os.walk(target_path, topdown=True):
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.') and not d.endswith('.egg-info')]
        
        relative_path_from_target = os.path.relpath(root, target_path)
        current_level = relative_path_from_target.count(os.sep) if relative_path_from_target != '.' else 0
        
        current_display_indent = indent_char * current_level
        if relative_path_from_target != '.':
            output_lines.append(f"{current_display_indent}{os.path.basename(root)}/")
        
        item_indent = indent_char * (current_level + 1)

        for d_name in sorted(dirs):
            output_lines.append(f"{item_indent}{d_name}/")

        for f_name in sorted(files):
            if f_name in exclude_files_completely or \
               f_name.startswith('.') or \
               any(f_name.endswith(ext) for ext in exclude_extensions_completely):
                continue

            file_path_absolute = os.path.join(root, f_name)
            relative_file_path_to_target = os.path.join(relative_path_from_target, f_name) if relative_path_from_target != '.' else f_name

            output_lines.append(f"{item_indent}{f_name}")

            _, file_extension = os.path.splitext(f_name)
            is_text_file_for_content = file_extension.lower() in TEXT_FILE_EXTENSIONS or f_name in TEXT_FILENAMES

            if is_text_file_for_content:
                output_lines.append(f"\n{item_indent}--- Conteúdo de: {relative_file_path_to_target} ---")
                try:
                    with open(file_path_absolute, 'r', encoding='utf-8', errors='ignore') as f_content:
                        file_actual_content = f_content.read()
                        indented_content = "\n".join([f"{item_indent}  | {line}" for line in file_actual_content.splitlines()])
                        output_lines.append(indented_content)
                except Exception as e:
                    output_lines.append(f"{item_indent}  [Erro ao ler conteúdo: {e}]")
                output_lines.append(f"{item_indent}--- Fim de: {relative_file_path_to_target} ---\n")
            
    return "\n".join(output_lines)


def main():
    script_full_path = os.path.abspath(sys.argv[0] if getattr(sys, 'frozen', False) else __file__)
    script_dir = os.path.dirname(script_full_path)
    script_filename = os.path.basename(script_full_path)

    parser = argparse.ArgumentParser(
        description="Gera um sumário do diretório atual, incluindo estrutura e conteúdo de arquivos textuais."
    )
    parser.add_argument(
        "-o", "--output",
        default="sumario_completo_diretorio.txt",
        help="Nome do arquivo de saída (padrão: sumario_completo_diretorio.txt)."
    )
    parser.add_argument(
        "--exclude-dirs", nargs='*', default=list(DEFAULT_EXCLUDE_DIRS),
        help=f"Diretórios a ignorar. Padrão: {' '.join(DEFAULT_EXCLUDE_DIRS)}"
    )
    parser.add_argument(
        "--exclude-ext", nargs='*', default=list(DEFAULT_EXCLUDE_EXTENSIONS),
        help=f"Extensões para ignorar completamente. Padrão: {' '.join(DEFAULT_EXCLUDE_EXTENSIONS)}"
    )
    parser.add_argument(
        "--exclude-files", nargs='*', default=list(DEFAULT_EXCLUDE_FILES),
        help=f"Arquivos específicos para ignorar completamente. Padrão: {' '.join(DEFAULT_EXCLUDE_FILES)}"
    )

    args = parser.parse_args()

    output_filename_basename = os.path.basename(args.output)
    output_file_path = os.path.join(script_dir, output_filename_basename) if not os.path.isabs(args.output) else args.output

    exclude_dirs_set = set(args.exclude_dirs)
    exclude_extensions_completely_set = set(args.exclude_ext)
    exclude_files_completely_set = set(args.exclude_files)
    # Garante que o próprio script e o arquivo de saída não sejam incluídos no sumário de conteúdo
    exclude_files_completely_set.add(script_filename)
    exclude_files_completely_set.add(output_filename_basename)

    directory_to_summarize = script_dir

    summary_content = []
    summary_content.append(f"SUMÁRIO DETALHADO DO DIRETÓRIO: {os.path.abspath(directory_to_summarize)}")
    summary_content.append(f"Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary_content.append(f"Script Gerador: {script_filename}")
    summary_content.append(f"Arquivo de Saída: {output_filename_basename}\n")
    summary_content.append(f"Diretórios Completamente Excluídos: {', '.join(sorted(list(exclude_dirs_set)))}")
    summary_content.append(f"Extensões Excluídas do Conteúdo: {', '.join(sorted(list(exclude_extensions_completely_set)))}")
    summary_content.append(f"Arquivos Excluídos do Conteúdo: {', '.join(sorted(list(set(args.exclude_files))))}")
    
    # --- SEÇÃO 1: ESTRUTURA COMPLETA DE DIRETÓRIOS E ARQUIVOS ---
    summary_content.append("\n\n" + "=" * 80)
    summary_content.append(" ESTRUTURA COMPLETA DE DIRETÓRIOS E ARQUIVOS")
    summary_content.append("=" * 80 + "\n")
    try:
        # Note que esta chamada apenas exclui diretórios, mostrando todos os arquivos
        structure_only = list_directory_structure(
            directory_to_summarize,
            exclude_dirs_set,
        )
        summary_content.append(structure_only)
    except Exception as e:
        summary_content.append(f"\n  Erro ao gerar a estrutura de diretórios: {e}")


    # --- SEÇÃO 2: CONTEÚDO DETALHADO DOS ARQUIVOS ---
    summary_content.append("\n\n" + "=" * 80)
    summary_content.append(" CONTEÚDO DETALHADO DOS ARQUIVOS TEXTUAIS")
    summary_content.append("=" * 80 + "\n")
    try:
        content_and_structure = get_directory_content_and_structure(
            directory_to_summarize,
            exclude_dirs_set,
            exclude_extensions_completely_set,
            exclude_files_completely_set
        )
        summary_content.append(content_and_structure)
    except Exception as e:
        summary_content.append(f"\n  Erro ao gerar conteúdo detalhado do diretório: {e}")

    summary_content.append("\n" + "=" * 80)
    summary_content.append("FIM DO SUMÁRIO")

    try:
        with open(output_file_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(summary_content))
        print(f"\nSumário completo gerado com sucesso em: {os.path.abspath(output_file_path)}")
    except Exception as e:
        print(f"Erro ao escrever o arquivo de sumário '{output_file_path}': {e}")

if __name__ == "__main__":
    main()