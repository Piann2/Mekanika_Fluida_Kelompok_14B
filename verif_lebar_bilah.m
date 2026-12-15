
clc;
clear;
close all;

%% ========================================================
% 1. PARAMETER MODEL
% =========================================================

rho = 1.225;       % Massa jenis udara (kg/m^3)
Cd = 1.2;          % Koefisien hambat
L = 0.87;          % Panjang bilah (m)

%% ========================================================
% 2. MEMBACA DATA HASIL PYTHON
% =========================================================

folder_script = fileparts(mfilename('fullpath'));

file_python = fullfile( ...
    folder_script, ...
    'hasil_gaya_hambat', ...
    'hasil_simulasi.csv');

if exist(file_python, 'file') ~= 2
    error(['File hasil_simulasi.csv tidak ditemukan. ' ...
           'Jalankan simulasi Python terlebih dahulu.']);
end

data_python = readtable(file_python);

% Mengambil data dari CSV
V_python = data_python.Kecepatan_Angin_m_s;
w_python = data_python.Lebar_Bilah_cm;
A_python = data_python.Luas_Proyeksi_m2;
F_python = data_python.Gaya_Hambat_N;

%% ========================================================
% 3. PERHITUNGAN ULANG MENGGUNAKAN MATLAB
% =========================================================

% Konversi lebar bilah dari cm ke meter
w_meter = w_python / 100;

% Menghitung luas proyeksi
A_matlab = w_meter .* L;

% Menghitung gaya hambat
F_matlab = 0.5 .* rho .* Cd .* A_matlab .* V_python.^2;

%% ========================================================
% 4. PERHITUNGAN ERROR DAN RMSE
% =========================================================

% Selisih hasil MATLAB dan Python
error_force = F_matlab - F_python;

% Error absolut
error_abs = abs(error_force);

% Error relatif dalam persen
error_percent = zeros(size(F_python));

nonzero_index = F_python ~= 0;

error_percent(nonzero_index) = ...
    (error_abs(nonzero_index) ./ ...
    abs(F_python(nonzero_index))) .* 100;

% Root Mean Square Error
RMSE = sqrt(mean(error_force.^2));

% Error maksimum
max_error = max(error_abs);

%% ========================================================
% 5. TABEL HASIL VERIFIKASI
% =========================================================

hasil_verifikasi = table( ...
    V_python, ...
    w_python, ...
    A_python, ...
    A_matlab, ...
    F_python, ...
    F_matlab, ...
    error_abs, ...
    error_percent, ...
    'VariableNames', { ...
    'Kecepatan_m_s', ...
    'Lebar_cm', ...
    'Luas_Python', ...
    'Luas_MATLAB', ...
    'Gaya_Python', ...
    'Gaya_MATLAB', ...
    'Error_Absolut', ...
    'Error_Persen'});

disp('==============================================');
disp(' VERIFIKASI LEBAR BILAH: PYTHON DAN MATLAB');
disp('==============================================');

disp(hasil_verifikasi);

fprintf('\nRMSE Gaya Hambat = %.10f N\n', RMSE);
fprintf('Error Maksimum   = %.10f N\n', max_error);

%% ========================================================
% 6. MENGAMBIL VARIASI PARAMETER
% =========================================================

variasi_angin = unique(V_python);
variasi_lebar = unique(w_python);

% Memastikan sembilan kombinasi tersedia
if numel(V_python) ~= ...
        numel(variasi_angin) * numel(variasi_lebar)

    error('Data CSV tidak membentuk matriks kombinasi yang lengkap.');

end

%% ========================================================
% 7. MEMBUAT GRAFIK VERIFIKASI LEBAR BILAH
% =========================================================

figure( ...
    'Color','white', ...
    'Position',[100 100 1100 650]);

hold on;
grid on;
box on;

for i = 1:length(variasi_angin)

    % Memilih data untuk satu kecepatan angin
    indeks = abs(V_python - variasi_angin(i)) < 1e-9;

    lebar = w_python(indeks);
    gaya_python = F_python(indeks);
    gaya_matlab = F_matlab(indeks);

    % Mengurutkan data berdasarkan lebar bilah
    [lebar, urutan] = sort(lebar);

    gaya_python = gaya_python(urutan);
    gaya_matlab = gaya_matlab(urutan);

    % Garis hasil MATLAB
    h = plot( ...
        lebar, ...
        gaya_matlab, ...
        '-o', ...
        'LineWidth',1.8, ...
        'MarkerSize',7, ...
        'DisplayName',sprintf( ...
        'MATLAB - Angin %g m/s',variasi_angin(i)));

    % Titik hasil Python dengan warna garis yang sama
    plot( ...
        lebar, ...
        gaya_python, ...
        'o', ...
        'LineStyle','none', ...
        'Color',h.Color, ...
        'MarkerSize',9, ...
        'LineWidth',1.5, ...
        'DisplayName',sprintf( ...
        'Python - Angin %g m/s',variasi_angin(i)));

end

xlabel('Lebar Bilah (cm)');
ylabel('Gaya Hambat (N)');

title(['Verifikasi MATLAB: Hubungan Lebar Bilah ' ...
       'terhadap Gaya Hambat']);

xticks(variasi_lebar);

legend('Location','eastoutside');

hold off;

%% ========================================================
% 8. MENYIMPAN HASIL VERIFIKASI
% =========================================================

file_hasil = fullfile( ...
    folder_script, ...
    'hasil_verifikasi_lebar_bilah.csv');

writetable(hasil_verifikasi,file_hasil);

file_grafik = fullfile( ...
    folder_script, ...
    'grafik_verifikasi_lebar_bilah.png');

exportgraphics( ...
    gcf, ...
    file_grafik, ...
    'Resolution',300);

fprintf('\n==============================================\n');
fprintf('VERIFIKASI BERHASIL\n');
fprintf('==============================================\n');

fprintf('Tabel hasil : %s\n',file_hasil);
fprintf('Grafik      : %s\n',file_grafik);
fprintf('RMSE        : %.10f N\n',RMSE);
fprintf('Error maks  : %.10f N\n',max_error);
