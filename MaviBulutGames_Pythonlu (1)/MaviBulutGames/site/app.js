// MAVİ BULUT GAMES — GitHub Releases indirme bağlantıları
const GITHUB_OWNER = "kaan66nazli-stack";
const GITHUB_REPO = "mavi-bulut-games";

const files = {
  kiyamet: {
    package: "kiyamet-mesaisi-tam-paket.zip",
    windows: "kiyamet-mesaisi-windows.exe",
    linux: "kiyamet-mesaisi-pardus-amd64.deb"
  },
  sinsi: {
    package: "sinsi-cocuk-3d-tam-paket.zip",
    windows: "sinsi-cocuk-3d-windows.exe",
    linux: "sinsi-cocuk-3d-pardus-amd64.deb"
  },
  koy: {
    package: "koy-0317-tam-paket.zip",
    windows: "koy-0317-windows.exe",
    linux: "koy-0317-pardus-amd64.deb"
  }
};

document.getElementById("year").textContent = new Date().getFullYear();
const repoUrl = `https://github.com/${GITHUB_OWNER}/${GITHUB_REPO}`;
document.getElementById("repoLink").href = repoUrl;

document.querySelectorAll(".download").forEach(link => {
  const gameFiles = files[link.dataset.game];
  const name = gameFiles[link.dataset.platform];

  link.href = `${repoUrl}/releases/latest/download/${name}`;
  link.target = "_blank";
  link.rel = "noopener";
});

document.getElementById("releaseNote").textContent =
  "Tam paket ZIP dosyası Python kaynak kodunu, Windows EXE'yi ve Pardus DEB paketini birlikte içerir. İndirmeler GitHub Releases üzerinden sunulur.";
