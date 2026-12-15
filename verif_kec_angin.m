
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
V_python = data_python{:,1};
w_python = data_python{:,2};
A_python = data_python{:,3};
F_python = data_python{:,4};

%% ========================================================
% 3. PERHITUNGAN ULANG MENGGUNAKAN MATLAB
% =========================================================

% Konversi lebar dari cm ke meter
w_meter = w_python / 100;

% Perhitungan luas proyeksi
A_matlab = w_meter .* L;

% Perhitungan gaya hambat
F_matlab = 0.5 .* rho .* Cd .* A_matlab .* V_python.^2;

%% ========================================================
% 4. PERHITUNGAN ERROR DAN RMSE
% =========================================================

% Error antara MATLAB dan Python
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
% 5. MENAMPILKAN TABEL HASIL VERIFIKASI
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
disp('       HASIL VERIFIKASI PYTHON DAN MATLAB');
disp('==============================================');

disp(hasil_verifikasi);

fprintf('\nRMSE Gaya Hambat = %.10f N\n', RMSE);
fprintf('Error Maksimum    = %.10f N\n', max_error);

%% ========================================================
% 6. MENYUSUN DATA UNTUK GRAFIK
% =========================================================

variasi_angin = unique(V_python);
variasi_lebar = unique(w_python);

F_grafik = zeros( ...
    length(variasi_lebar), ...
    length(variasi_angin));

for i = 1:length(variasi_lebar)

    for j = 1:length(variasi_angin)

        indeks = ...
            abs(w_python - variasi_lebar(i)) < 1e-9 & ...
            abs(V_python - variasi_angin(j)) < 1e-9;

        if sum(indeks) ~= 1

            error('Kombinasi parameter pada CSV tidak lengkap.');

        end

        F_grafik(i,j) = F_matlab(indeks);

    end

end

%% ========================================================
% 7. MEMBUAT GRAFIK VERIFIKASI MATLAB
% =========================================================

figure( ...
    'Color','white', ...
    'Position',[100 100 1100 650]);

hold on;
grid on;
box on;

marker = {'o','s','^'};

for i = 1:length(variasi_lebar)

    plot( ...
        variasi_angin, ...
        F_grafik(i,:), ...
        '-o', ...
        'LineWidth',1.8, ...
        'Marker',marker{mod(i-1,3)+1}, ...
        'MarkerSize',7, ...
        'DisplayName',sprintf( ...
        'Lebar %g cm',variasi_lebar(i)));

end

xlabel('Kecepatan Angin (m/s)');
ylabel('Gaya Hambat (N)');

title('Verifikasi MATLAB: Kecepatan Angin terhadap Gaya Hambat');

legend('Location','eastoutside');

xticks(variasi_angin);

xlim([min(variasi_angin)-0.5, ...
      max(variasi_angin)+0.5]);

%% ========================================================
% 8. MENYIMPAN HASIL
% =========================================================

file_hasil = fullfile( ...
    folder_script, ...
    'hasil_verifikasi_MATLAB.csv');

writetable(hasil_verifikasi,file_hasil);

file_grafik = fullfile( ...
    folder_script, ...
    'grafik_verifikasi_MATLAB.png');

exportgraphics(gcf,file_grafik,'Resolution',300);

fprintf('\nFile verifikasi berhasil disimpan.\n');
fprintf('Tabel : %s\n',file_hasil);
fprintf('Grafik: %s\n',file_grafik);

hold off;
