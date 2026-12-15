
clc;
clear;
close all;

% ==========================================
% SIMULASI GAYA HAMBAT BILAH KINCIR ANGIN
% ==========================================

% Parameter simulasi
rho = 1.225;       % Massa jenis udara (kg/m^3)
Cd = 1.2;          % Koefisien hambat
A = 0.1;           % Luas proyeksi bilah (m^2)
jumlah_bilah = 3;  % Jumlah bilah

% Kecepatan angin dari simulasi Python
v_input = 4;       % Kecepatan angin (m/s)

% ==========================================
% PERHITUNGAN GAYA HAMBAT
% ==========================================

Fd_input = 0.5 * rho * Cd * A * v_input^2;

% Menampilkan hasil
fprintf('====================================\n');
fprintf(' SIMULASI GAYA HAMBAT BILAH KINCIR\n');
fprintf('====================================\n');

fprintf('Jumlah bilah       : %d bilah\n', jumlah_bilah);
fprintf('Kecepatan angin    : %.2f m/s\n', v_input);
fprintf('Massa jenis udara  : %.3f kg/m^3\n', rho);
fprintf('Koefisien hambat   : %.2f\n', Cd);
fprintf('Luas proyeksi      : %.3f m^2\n', A);

fprintf('------------------------------------\n');
fprintf('Gaya hambat        : %.4f N\n', Fd_input);
fprintf('====================================\n');

% ==========================================
% GRAFIK GAYA HAMBAT TERHADAP KECEPATAN
% ==========================================

v = linspace(2,20,100);

Fd = 0.5 * rho * Cd * A .* v.^2;

figure('Name','Simulasi Gaya Hambat');

plot(v,Fd,'b-','LineWidth',2);
hold on;

% Menandai kecepatan input 4 m/s
plot(v_input,Fd_input,'ro',...
    'MarkerSize',9,...
    'MarkerFaceColor','r');

% Garis bantu
xline(v_input,'--r','4 m/s');
yline(Fd_input,'--r');

title('Hubungan Kecepatan Angin terhadap Gaya Hambat');
xlabel('Kecepatan Angin (m/s)');
ylabel('Gaya Hambat (N)');

legend('Kurva Gaya Hambat','Hasil pada 4 m/s',...
    'Location','northwest');

grid on;
xlim([2 20]);

hold off;
