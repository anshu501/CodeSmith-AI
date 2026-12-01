import os
import uuid
import git


REPOSITORY_DIR = "repositories"


def clone_repository(repo_url: str):
   

    os.makedirs(REPOSITORY_DIR, exist_ok=True)

    repository_name = repo_url.rstrip("/").split("/")[-1]

    if repository_name.endswith(".git"):
        repository_name = repository_name[:-4]

    # Generate a unique folder name for every clone
    unique_id = uuid.uuid4().hex[:8]

    folder_name = f"{repository_name}_{unique_id}"

    repository_path = os.path.join(
        REPOSITORY_DIR,
        folder_name
    )

    print(f"Cloning repository: {repo_url}")
    print(f"Destination: {repository_path}")


    git.Repo.clone_from(
        repo_url,
        repository_path
    )

    print(f"Repository cloned to: {repository_path}")

    return repository_path