// Ubah ke endpoint FastAPI/Flask jika backend Python aktif
const SUMBER_DATA = 'data/hotspots.json';

const dataCadangan = [
  { id: 'HS-01', kecamatan: 'Kec. Sebangau Kuala', kabupaten: 'Pulang Pisau', provinsi: 'Kalimantan Tengah', wilayah: 'Kalimantan', lat: -2.85, lng: 114.15, confidence: 96, frp: 92.4, jenisLahan: 'Gambut', kedalamanGambut: 3.8, jarakPermukiman: 1.6, kecepatanAngin: 26, luasEstimasi: 168.5, akurasiPenanganan: 94, status: 'Belum Ditangani' },
  { id: 'HS-02', kecamatan: 'Kec. Tulung Selapan', kabupaten: 'Ogan Komering Ilir', provinsi: 'Sumatera Selatan', wilayah: 'Sumatera', lat: -3.15, lng: 105.32, confidence: 94, frp: 86.2, jenisLahan: 'Gambut', kedalamanGambut: 3.4, jarakPermukiman: 1.9, kecepatanAngin: 23, luasEstimasi: 145.0, akurasiPenanganan: 92, status: 'Belum Ditangani' },
  { id: 'HS-03', kecamatan: 'Kec. Matan Hilir Selatan', kabupaten: 'Ketapang', provinsi: 'Kalimantan Barat', wilayah: 'Kalimantan', lat: -1.85, lng: 110.45, confidence: 91, frp: 79.5, jenisLahan: 'Gambut', kedalamanGambut: 2.9, jarakPermukiman: 2.3, kecepatanAngin: 21, luasEstimasi: 118.2, akurasiPenanganan: 90, status: 'Belum Ditangani' },
  { id: 'HS-04', kecamatan: 'Kec. Tanah Putih', kabupaten: 'Rokan Hilir', provinsi: 'Riau', wilayah: 'Sumatera', lat: 1.65, lng: 100.95, confidence: 89, frp: 74.8, jenisLahan: 'Gambut', kedalamanGambut: 2.6, jarakPermukiman: 2.8, kecepatanAngin: 19, luasEstimasi: 96.4, akurasiPenanganan: 89, status: 'Belum Ditangani' },
  { id: 'HS-05', kecamatan: 'Kec. Liang Anggang', kabupaten: 'Banjarbaru', provinsi: 'Kalimantan Selatan', wilayah: 'Kalimantan', lat: -3.42, lng: 114.75, confidence: 88, frp: 68.0, jenisLahan: 'Gambut', kedalamanGambut: 1.8, jarakPermukiman: 1.4, kecepatanAngin: 22, luasEstimasi: 74.0, akurasiPenanganan: 91, status: 'Belum Ditangani' },
  { id: 'HS-06', kecamatan: 'Kec. Muara Kaman', kabupaten: 'Kutai Kartanegara', provinsi: 'Kalimantan Timur', wilayah: 'Kalimantan', lat: -0.35, lng: 116.65, confidence: 84, frp: 61.5, jenisLahan: 'Gambut', kedalamanGambut: 2.1, jarakPermukiman: 4.2, kecepatanAngin: 17, luasEstimasi: 63.8, akurasiPenanganan: 87, status: 'Belum Ditangani' },
  { id: 'HS-07', kecamatan: 'Kec. Animha', kabupaten: 'Merauke', provinsi: 'Papua Selatan', wilayah: 'Papua', lat: -7.85, lng: 140.25, confidence: 85, frp: 58.3, jenisLahan: 'Gambut', kedalamanGambut: 1.5, jarakPermukiman: 5.4, kecepatanAngin: 24, luasEstimasi: 82.0, akurasiPenanganan: 86, status: 'Belum Ditangani' },
  { id: 'HS-08', kecamatan: 'Kec. Parigi Selatan', kabupaten: 'Parigi Moutong', provinsi: 'Sulawesi Tengah', wilayah: 'Sulawesi-Maluku', lat: -0.88, lng: 120.15, confidence: 81, frp: 49.2, jenisLahan: 'Mineral', kedalamanGambut: 0, jarakPermukiman: 2.6, kecepatanAngin: 20, luasEstimasi: 41.5, akurasiPenanganan: 88, status: 'Belum Ditangani' },
  { id: 'HS-09', kecamatan: 'Kec. Banyuputih', kabupaten: 'Situbondo', provinsi: 'Jawa Timur', wilayah: 'Jawa-Nusra', lat: -7.82, lng: 114.38, confidence: 79, frp: 44.6, jenisLahan: 'Mineral', kedalamanGambut: 0, jarakPermukiman: 3.1, kecepatanAngin: 25, luasEstimasi: 34.2, akurasiPenanganan: 90, status: 'Belum Ditangani' },
  { id: 'HS-10', kecamatan: 'Kec. Pandawai', kabupaten: 'Sumba Timur', provinsi: 'Nusa Tenggara Timur', wilayah: 'Jawa-Nusra', lat: -9.75, lng: 120.28, confidence: 76, frp: 39.8, jenisLahan: 'Mineral', kedalamanGambut: 0, jarakPermukiman: 3.9, kecepatanAngin: 27, luasEstimasi: 48.6, akurasiPenanganan: 85, status: 'Belum Ditangani' }
];

const state = {
  semuaData: [],
  terpilihId: null,
  zonaWaktu: 'Asia/Jakarta',
  zoom: 1,
  panX: 0,
  panY: 0,
  totalDisposisi: 0,
  bobot: {
    gambut: 30,
    frp: 25,
    jarak: 20,
    angin: 15,
    conf: 10
  }
};

const trenHarian = [
  { hari: 'Sab', jumlah: 18 },
  { hari: 'Min', jumlah: 24 },
  { hari: 'Sen', jumlah: 21 },
  { hari: 'Sel', jumlah: 31 },
  { hari: 'Rab', jumlah: 38 },
  { hari: 'Kam', jumlah: 45 },
  { hari: 'Jum', jumlah: 52 }
];

const fokusPeta = {
  'SEMUA': { zoom: 1, x: 0, y: 0 },
  'Kalimantan': { zoom: 2.3, x: -490, y: -165 },
  'Sumatera': { zoom: 2.1, x: -75, y: -155 },
  'Jawa-Nusra': { zoom: 2.2, x: -520, y: -440 },
  'Sulawesi-Maluku': { zoom: 2.3, x: -830, y: -195 },
  'Papua': { zoom: 2.2, x: -1150, y: -275 }
};

function updateJam() {
  const sekarang = new Date();
  const jamStr = sekarang.toLocaleTimeString('id-ID', {
    timeZone: state.zonaWaktu,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  }).replace(/\./g, ':');

  const tglStr = sekarang.toLocaleDateString('id-ID', {
    timeZone: state.zonaWaktu,
    weekday: 'long',
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  });

  document.getElementById('jam-live').textContent = jamStr;
  document.getElementById('tanggal-live').textContent = tglStr;
}

function hitungSkor(item) {
  const b = state.bobot;
  const totalBobot = b.gambut + b.frp + b.jarak + b.angin + b.conf;

  const nilaiGambut = item.jenisLahan === 'Gambut'
    ? Math.min(100, 65 + (item.kedalamanGambut * 9))
    : 25;
  const nilaiFrp = Math.min(100, (item.frp / 100) * 100);
  const nilaiJarak = Math.max(10, Math.min(100, ((8 - item.jarakPermukiman) / 7) * 100));
  const nilaiAngin = Math.min(100, (item.kecepatanAngin / 30) * 100);
  const nilaiConf = Math.min(100, item.confidence);

  const pGambut = (nilaiGambut * b.gambut) / totalBobot;
  const pFrp = (nilaiFrp * b.frp) / totalBobot;
  const pJarak = (nilaiJarak * b.jarak) / totalBobot;
  const pAngin = (nilaiAngin * b.angin) / totalBobot;
  const pConf = (nilaiConf * b.conf) / totalBobot;

  const skor = Math.round(pGambut + pFrp + pJarak + pAngin + pConf);
  const kategori = skor >= 80 ? 'P1' : skor >= 60 ? 'P2' : 'P3';

  return {
    skor,
    kategori,
    rincian: [
      { label: 'Kerawanan Lahan Gambut', nilai: Math.round(nilaiGambut), poin: pGambut.toFixed(1), bobot: Math.round((b.gambut / totalBobot) * 100) },
      { label: 'Intensitas Panas (FRP)', nilai: Math.round(nilaiFrp), poin: pFrp.toFixed(1), bobot: Math.round((b.frp / totalBobot) * 100) },
      { label: 'Kedekatan Permukiman', nilai: Math.round(nilaiJarak), poin: pJarak.toFixed(1), bobot: Math.round((b.jarak / totalBobot) * 100) },
      { label: 'Kecepatan Angin', nilai: Math.round(nilaiAngin), poin: pAngin.toFixed(1), bobot: Math.round((b.angin / totalBobot) * 100) },
      { label: 'Kepercayaan Deteksi', nilai: Math.round(nilaiConf), poin: pConf.toFixed(1), bobot: Math.round((b.conf / totalBobot) * 100) }
    ]
  };
}

function hitungAkurasiArmada(item, armada) {
  const gambutDalam = item.jenisLahan === 'Gambut' && item.kedalamanGambut >= 2.5;
  const kategori = item.hasil.kategori;

  if (gambutDalam) {
    if (armada.includes('Water Bombing')) return 96;
    if (armada.includes('Modifikasi Cuaca')) return 79;
    return 62;
  }

  if (kategori === 'P1' || kategori === 'P2') {
    if (armada.includes('Water Bombing')) return 92;
    if (armada.includes('Tim Reaksi Cepat')) return 89;
    return 75;
  }

  if (armada.includes('Tim Reaksi Cepat')) return 95;
  if (armada.includes('Modifikasi Cuaca')) return 81;
  return 71;
}

function updateInfoAkurasiArmada(item) {
  if (!item) return;
  const armada = document.getElementById('pilih-armada').value;
  const akurasi = hitungAkurasiArmada(item, armada);
  const el = document.getElementById('detail-akurasi-armada');

  const label = akurasi >= 90 ? 'Sangat Tepat' : akurasi >= 78 ? 'Cukup Tepat' : 'Kurang Efektif';
  el.textContent = `${akurasi}% (${label})`;
  el.className = `font-mono font-bold ${
    akurasi >= 90 ? 'text-emerald-700' : akurasi >= 78 ? 'text-amber-600' : 'text-red-600'
  }`;
}

function koordinatKeSvg(lat, lng) {
  const x = 60 + ((lng - 95) / 46) * 815;
  const y = 65 + ((6 - lat) / 17) * 280;
  return { x, y };
}

function ambilDataTersaring() {
  const fPrioritas = document.getElementById('filter-prioritas').value;
  const fWilayah = document.getElementById('filter-wilayah').value;
  const fLahan = document.getElementById('filter-lahan').value;
  const kataKunci = document.getElementById('input-cari').value.trim().toLowerCase();

  return state.semuaData
    .map(item => ({ ...item, hasil: hitungSkor(item) }))
    .filter(item => {
      if (fPrioritas !== 'SEMUA' && item.hasil.kategori !== fPrioritas) return false;
      if (fWilayah !== 'SEMUA' && item.wilayah !== fWilayah) return false;
      if (fLahan !== 'SEMUA' && item.jenisLahan !== fLahan) return false;
      if (kataKunci) {
        const teks = `${item.id} ${item.kecamatan} ${item.kabupaten} ${item.provinsi} ${item.status}`.toLowerCase();
        if (!teks.includes(kataKunci)) return false;
      }
      return true;
    })
    .sort((a, b) => b.hasil.skor - a.hasil.skor);
}

function renderKpi(daftar) {
  const kritis = daftar.filter(d => d.hasil.kategori === 'P1').length;
  const totalLuas = daftar.reduce((sum, d) => sum + d.luasEstimasi, 0);
  const luasGambut = daftar
    .filter(d => d.jenisLahan === 'Gambut')
    .reduce((sum, d) => sum + d.luasEstimasi, 0);
  const persenGambut = totalLuas > 0 ? Math.round((luasGambut / totalLuas) * 100) : 0;

  const rataAkurasi = daftar.length > 0
    ? (daftar.reduce((sum, d) => sum + (d.akurasiPenanganan || 88), 0) / daftar.length).toFixed(1)
    : '0.0';

  document.getElementById('kpi-total').textContent = daftar.length;
  document.getElementById('kpi-kritis').textContent = kritis;
  document.getElementById('kpi-luas').textContent = `${totalLuas.toFixed(1)} Ha`;
  document.getElementById('kpi-gambut').textContent = `${persenGambut}% Gambut`;
  document.getElementById('kpi-akurasi').textContent = `${rataAkurasi}%`;
  document.getElementById('kpi-disposisi').textContent = `${state.totalDisposisi} Terdisposisi`;
}

function kelasStatus(status) {
  if (status === 'Terdisposisi') return 'text-emerald-600 font-semibold';
  if (status && status.startsWith('Prediksi')) return 'text-orange-600 font-semibold';
  return '';
}

function renderAntrean(daftar) {
  const wadah = document.getElementById('daftar-antrean');
  document.getElementById('jumlah-antrean').textContent = `${daftar.length} lokasi`;

  if (!daftar.length) {
    wadah.innerHTML = `<div class="p-6 text-center text-xs text-slate-400">Tidak ada lokasi yang sesuai filter.</div>`;
    return;
  }

  if (!daftar.some(d => d.id === state.terpilihId)) {
    state.terpilihId = daftar[0].id;
  }

  wadah.innerHTML = daftar.map((item, idx) => {
    const aktif = item.id === state.terpilihId ? 'terpilih' : '';
    const warnaBadge = item.hasil.kategori === 'P1'
      ? 'bg-red-100 text-red-700'
      : item.hasil.kategori === 'P2'
        ? 'bg-orange-100 text-orange-700'
        : 'bg-amber-100 text-amber-800';

    return `
      <div class="item-antrean p-3 ${aktif}" data-id="${item.id}">
        <div class="flex items-start justify-between gap-2">
          <div class="flex items-center gap-2 min-w-0">
            <span class="font-mono text-xs font-bold text-slate-400 shrink-0">#${idx + 1}</span>
            <div class="min-w-0">
              <div class="text-xs font-bold text-slate-900 truncate">${item.kecamatan}</div>
              <div class="text-[11px] text-slate-500 truncate">${item.kabupaten}, ${item.provinsi}</div>
            </div>
          </div>
          <span class="font-mono text-xs font-extrabold px-2 py-0.5 rounded shrink-0 ${warnaBadge}">
            ${item.hasil.skor}
          </span>
        </div>
        <div class="mt-2 flex items-center justify-between gap-2 text-[11px] text-slate-500">
          <span class="shrink-0">${item.jenisLahan} • ${item.luasEstimasi} Ha</span>
          <span class="truncate ${kelasStatus(item.status)}">
            ${item.status}
          </span>
        </div>
      </div>
    `;
  }).join('');

  wadah.querySelectorAll('.item-antrean').forEach(el => {
    el.addEventListener('click', () => {
      state.terpilihId = el.dataset.id;
      renderSemua();
    });
  });
}

function labelPetaSingkat(item) {
  if (item.id && item.id.startsWith('NLP-')) {
    return `${item.id} (${item.provinsi})`;
  }
  return item.kecamatan.replace('Kec. ', '');
}

function renderPeta(daftar) {
  const layerTitik = document.getElementById('layer-titik');
  const tampilRadius = document.getElementById('toggle-radius').checked;

  layerTitik.innerHTML = daftar.map(item => {
    const { x, y } = koordinatKeSvg(item.lat, item.lng);
    const terpilih = item.id === state.terpilihId;
    const isNlp = item.id && item.id.startsWith('NLP-');
    const warna = item.hasil.kategori === 'P1'
      ? '#ef4444'
      : item.hasil.kategori === 'P2'
        ? '#f97316'
        : '#facc15';
    const radiusInti = terpilih ? 6.5 : 4.8;

    return `
      <g class="titik-api" data-id="${item.id}" transform="translate(${x.toFixed(1)}, ${y.toFixed(1)})">
        ${tampilRadius ? `<circle r="15" fill="none" stroke="${isNlp ? '#34d399' : '#38bdf8'}" stroke-width="0.7" stroke-dasharray="2 2" opacity="0.65" />` : ''}
        <circle r="${radiusInti + 3}" fill="${warna}" class="lingkaran-denyut" />
        <circle r="${radiusInti}" fill="${warna}" stroke="${terpilih ? '#ffffff' : '#0f172a'}" stroke-width="${terpilih ? 2 : 1.2}" />
        ${terpilih ? `<text y="-11" text-anchor="middle" fill="#ffffff" font-size="9" font-weight="700">${labelPetaSingkat(item)}</text>` : ''}
      </g>
    `;
  }).join('');

  layerTitik.querySelectorAll('.titik-api').forEach(el => {
    el.addEventListener('click', () => {
      state.terpilihId = el.dataset.id;
      renderSemua();
    });
  });
}

function renderDetail(daftar) {
  const item = daftar.find(d => d.id === state.terpilihId);
  if (!item) return;

  const { skor, kategori, rincian } = item.hasil;
  const badgeKat = document.getElementById('detail-kategori');
  badgeKat.textContent = kategori === 'P1' ? 'KRITIS P1' : kategori === 'P2' ? 'TINGGI P2' : 'SEDANG P3';
  badgeKat.className = `text-[11px] font-bold px-2 py-0.5 rounded ${
    kategori === 'P1' ? 'bg-red-100 text-red-700' : kategori === 'P2' ? 'bg-orange-100 text-orange-700' : 'bg-amber-100 text-amber-800'
  }`;

  const badgeStatus = document.getElementById('detail-status');
  badgeStatus.textContent = item.status;
  if (item.status === 'Terdisposisi') {
    badgeStatus.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-700';
  } else if (item.status && item.status.startsWith('Prediksi')) {
    badgeStatus.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-orange-100 text-orange-700';
  } else {
    badgeStatus.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-600';
  }

  document.getElementById('detail-kode').textContent = item.id;
  document.getElementById('detail-kecamatan').textContent = item.kecamatan;
  document.getElementById('detail-wilayah').textContent = `${item.kabupaten}, Prov. ${item.provinsi}`;
  document.getElementById('detail-koordinat').textContent = `${item.lat.toFixed(3)}°, ${item.lng.toFixed(3)}° • FRP ${item.frp} MW`;
  document.getElementById('detail-skor').textContent = skor;
  document.getElementById('detail-luas').textContent = `${item.luasEstimasi} Ha`;
  document.getElementById('detail-lahan').textContent = item.jenisLahan === 'Gambut'
    ? `Gambut (${item.kedalamanGambut} m)`
    : 'Tanah Mineral';
  document.getElementById('detail-jarak').textContent = `${item.jarakPermukiman} km`;
  document.getElementById('detail-angin').textContent = `${item.kecepatanAngin} km/jam`;

  document.getElementById('rincian-kriteria').innerHTML = rincian.map(r => `
    <div>
      <div class="flex justify-between text-[11px] mb-1">
        <span class="text-slate-600 font-medium">${r.label} <span class="text-slate-400">(${r.bobot}%)</span></span>
        <span class="font-mono font-bold text-slate-800">+${r.poin}</span>
      </div>
      <div class="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
        <div class="h-full bg-orange-500 rounded-full" style="width: ${r.nilai}%"></div>
      </div>
    </div>
  `).join('');

  let saran = 'Siagakan posko kecamatan untuk patroli darat dan pemantauan sebaran asap berkala.';
  if (kategori === 'P1' && item.jenisLahan === 'Gambut') {
    saran = `Kerahkan helikopter water bombing segera untuk pembasahan gambut sedalam ${item.kedalamanGambut} m serta buat sekat bakar guna melindungi permukiman berjarak ${item.jarakPermukiman} km.`;
  } else if (kategori === 'P1' || kategori === 'P2') {
    saran = `Turunkan Tim Reaksi Cepat (TRC) dengan pompa bertekanan tinggi dan koordinasikan suplai embung terdekat sebelum angin ${item.kecepatanAngin} km/jam memperluas kepala api.`;
  }
  document.getElementById('detail-rekomendasi').textContent = saran;

  updateInfoAkurasiArmada(item);
}

function renderGrafikTren() {
  const maxVal = Math.max(...trenHarian.map(t => t.jumlah));
  document.getElementById('grafik-tren').innerHTML = trenHarian.map((t, i) => {
    const tinggi = Math.round((t.jumlah / maxVal) * 100);
    const warna = i === trenHarian.length - 1 ? 'bg-orange-600' : 'bg-slate-700';
    return `
      <div class="flex flex-col items-center gap-1 h-full justify-end">
        <span class="text-[10px] font-mono font-bold text-slate-600">${t.jumlah}</span>
        <div class="w-full ${warna} rounded-t transition-all" style="height: ${tinggi}%"></div>
        <span class="text-[10px] text-slate-500">${t.hari}</span>
      </div>
    `;
  }).join('');
}

function terapkanTransformPeta() {
  const vp = document.getElementById('viewport-peta');
  vp.setAttribute('transform', `translate(${state.panX}, ${state.panY}) scale(${state.zoom})`);
}

function renderSemua() {
  const daftar = ambilDataTersaring();
  renderKpi(daftar);
  renderAntrean(daftar);
  renderPeta(daftar);
  renderDetail(daftar);
}

function csvCell(val) {
  return `"${String(val).replace(/"/g, '""')}"`;
}

function eksporCsv() {
  const daftar = ambilDataTersaring();
  const header = ['Peringkat', 'ID', 'Lokasi/Laporan', 'Kabupaten', 'Provinsi', 'Jenis Lahan', 'Luas (Ha)', 'Skor', 'Prioritas', 'Akurasi (%)', 'Status'];
  const baris = daftar.map((d, i) => [
    i + 1, csvCell(d.id), csvCell(d.kecamatan), csvCell(d.kabupaten), csvCell(d.provinsi),
    csvCell(d.jenisLahan), d.luasEstimasi, d.hasil.skor, d.hasil.kategori, d.akurasiPenanganan || 88, csvCell(d.status)
  ].join(','));

  const blob = new Blob([[header.join(','), ...baris].join('\n')], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `prioritas_karhutla_bnpb_${new Date().toISOString().slice(0, 10)}.csv`;
  link.click();
}

function pasangEvent() {
  document.querySelectorAll('.btn-zona').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.btn-zona').forEach(b => b.classList.remove('aktif'));
      btn.classList.add('aktif');
      state.zonaWaktu = btn.dataset.zona;
      updateJam();
    });
  });

  ['filter-prioritas', 'filter-wilayah', 'filter-lahan'].forEach(id => {
    document.getElementById(id).addEventListener('change', renderSemua);
  });
  document.getElementById('input-cari').addEventListener('input', renderSemua);

  document.getElementById('toggle-gambut').addEventListener('change', e => {
    document.getElementById('layer-gambut').style.display = e.target.checked ? 'inline' : 'none';
  });
  document.getElementById('toggle-radius').addEventListener('change', renderSemua);

  document.querySelectorAll('.btn-fokus').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.btn-fokus').forEach(b => b.classList.remove('aktif'));
      btn.classList.add('aktif');
      const target = fokusPeta[btn.dataset.fokus];
      state.zoom = target.zoom;
      state.panX = target.x;
      state.panY = target.y;
      terapkanTransformPeta();
    });
  });

  document.getElementById('zoom-in').addEventListener('click', () => {
    state.zoom = Math.min(3.5, +(state.zoom + 0.3).toFixed(1));
    terapkanTransformPeta();
  });
  document.getElementById('zoom-out').addEventListener('click', () => {
    state.zoom = Math.max(1, +(state.zoom - 0.3).toFixed(1));
    if (state.zoom === 1) { state.panX = 0; state.panY = 0; }
    terapkanTransformPeta();
  });
  document.getElementById('zoom-reset').addEventListener('click', () => {
    state.zoom = 1;
    state.panX = 0;
    state.panY = 0;
    terapkanTransformPeta();
  });

  const svgPeta = document.getElementById('peta-indonesia');
  let sedangGeser = false;
  let awalX = 0, awalY = 0;

  svgPeta.addEventListener('mousedown', e => {
    if (e.target.closest('.titik-api')) return;
    sedangGeser = true;
    awalX = e.clientX - state.panX;
    awalY = e.clientY - state.panY;
  });
  window.addEventListener('mousemove', e => {
    if (!sedangGeser) return;
    state.panX = e.clientX - awalX;
    state.panY = e.clientY - awalY;
    terapkanTransformPeta();
  });
  window.addEventListener('mouseup', () => {
    sedangGeser = false;
  });

  document.getElementById('pilih-armada').addEventListener('change', () => {
    const daftar = ambilDataTersaring();
    const item = daftar.find(d => d.id === state.terpilihId);
    updateInfoAkurasiArmada(item);
  });

  document.getElementById('btn-disposisi').addEventListener('click', () => {
    const daftar = ambilDataTersaring();
    const item = daftar.find(d => d.id === state.terpilihId);
    if (!item) return;

    const armada = document.getElementById('pilih-armada').value;
    const akurasi = hitungAkurasiArmada(item, armada);
    const dataAsli = state.semuaData.find(d => d.id === item.id);

    if (dataAsli) {
      if (dataAsli.status !== 'Terdisposisi') {
        dataAsli.status = 'Terdisposisi';
        state.totalDisposisi += 1;
      }
      dataAsli.akurasiPenanganan = akurasi;
    }

    const log = document.getElementById('log-disposisi');
    if (log.querySelector('.italic')) log.innerHTML = '';
    const waktu = document.getElementById('jam-live').textContent;
    log.insertAdjacentHTML(
      'afterbegin',
      `<li><span class="font-mono text-slate-400">[${waktu}]</span> <b>${item.kecamatan}</b> → ${armada} <span class="font-mono font-semibold text-emerald-700">[Akurasi ${akurasi}%]</span></li>`
    );
    renderSemua();
  });

  const modal = document.getElementById('modal-bobot');
  document.getElementById('btn-buka-bobot').addEventListener('click', () => {
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  });
  document.getElementById('btn-tutup-bobot').addEventListener('click', () => {
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  });

  const keys = ['gambut', 'frp', 'jarak', 'angin', 'conf'];
  keys.forEach(k => {
    const slider = document.getElementById(`range-${k}`);
    slider.addEventListener('input', () => {
      document.getElementById(`val-${k}`).textContent = `${slider.value}%`;
    });
  });

  document.getElementById('btn-reset-bobot').addEventListener('click', () => {
    const def = { gambut: 30, frp: 25, jarak: 20, angin: 15, conf: 10 };
    keys.forEach(k => {
      document.getElementById(`range-${k}`).value = def[k];
      document.getElementById(`val-${k}`).textContent = `${def[k]}%`;
    });
  });

  document.getElementById('btn-terapkan-bobot').addEventListener('click', () => {
    keys.forEach(k => {
      state.bobot[k] = Number(document.getElementById(`range-${k}`).value);
    });
    modal.classList.add('hidden');
    modal.classList.remove('flex');
    renderSemua();
  });

  document.getElementById('btn-ekspor').addEventListener('click', eksporCsv);
}

async function init() {
  updateJam();
  setInterval(updateJam, 1000);
  renderGrafikTren();
  pasangEvent();

  try {
    const res = await fetch(SUMBER_DATA);
    state.semuaData = await res.json();
  } catch (err) {
    try {
      const resRoot = await fetch('hotspots.json');
      state.semuaData = await resRoot.json();
    } catch (e) {
      state.semuaData = dataCadangan;
    }
  }

  renderSemua();
}

init();
