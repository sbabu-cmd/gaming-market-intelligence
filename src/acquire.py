from pathlib import Path
import hashlib, subprocess, tempfile, zipfile

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"games.zip"
        subprocess.run(["curl","-fsSL","--retry","3","https://www.kaggle.com/api/v1/datasets/download/rush4ratio/video-game-sales-with-ratings","-o",str(path)],check=True)
        with zipfile.ZipFile(path) as archive:
            data = archive.read("Video_Games_Sales_as_at_22_Dec_2016.csv")
        if hashlib.sha256(data).hexdigest() != "4ad802a9e51792e7a96b84da4501e5f64c97484d937ede9441d2e1145c1d7b03":
            raise ValueError("Source changed. Review before replacing the snapshot.")
        Path("data/raw/games.csv").write_bytes(data)
