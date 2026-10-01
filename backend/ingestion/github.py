import os
import shutil
import git


REPOSITORY_DIR = "repositories"


def clone_repository(repo_url: str) -> str:
    """
    Clone a GitHub repository locally.

    Returns:
        Path to the cloned repository.
    """

    os.makedirs(REPOSITORY_DIR, exist_ok=True)

    repository_name = repo_url.rstrip("/").split("/")[-1]

    if repository_name.endswith(".git"):
        repository_name = repository_name[:-4]

    repository_path = os.path.join(
        REPOSITORY_DIR,
        repository_name
    )

    # If repository already exists, remove it
    if os.path.exists(repository_path):
        shutil.rmtree(repository_path)

    print(f"Cloning repository: {repo_url}")

    git.Repo.clone_from(
        repo_url,
        repository_path
    )

    print(f"Repository cloned to: {repository_path}")

    return repository_path