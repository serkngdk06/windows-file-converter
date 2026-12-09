// Dosya Dönüştürücü - Windows kurulum sihirbazı.
// Derlemek için: kurulum\sihirbaz\derle.bat (Windows'taki .NET Framework derleyicisini kullanır).
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Dosya Dönüştürücü Kurulum")]
[assembly: AssemblyDescription("Dosya Dönüştürücü Kurulum")]
[assembly: AssemblyProduct("Dosya Dönüştürücü")]
[assembly: AssemblyCompany("Serkan Gedik")]
[assembly: AssemblyCopyright("Serkan Gedik")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

static class Program
{
    [STAThread]
    static int Main(string[] args)
    {
        bool kaldir = Var(args, "/kaldir");
        bool sessiz = Var(args, "/sessiz");

        if (kaldir)
        {
            // Program klasörünün içinden çalışıyorsak kendimizi silemeyiz: geçici klasöre kopyalanıp oradan çalış.
            string exe = Application.ExecutablePath;
            if (exe.StartsWith(Sihirbaz.Motor, StringComparison.OrdinalIgnoreCase))
            {
                string gecici = Path.Combine(Path.GetTempPath(), "DosyaDonusturucuKaldir");
                Directory.CreateDirectory(gecici);
                string yeniExe = Path.Combine(gecici, "Kurulum.exe");
                File.Copy(exe, yeniExe, true);
                string betik = Path.Combine(Path.GetDirectoryName(exe), "kaldir.ps1");
                if (File.Exists(betik)) File.Copy(betik, Path.Combine(gecici, "kaldir.ps1"), true);
                Process.Start(new ProcessStartInfo(yeniExe, string.Join(" ", args)) { WorkingDirectory = gecici });
                return 0;
            }
        }

        if (sessiz)
        {
            string betik = kaldir ? Sihirbaz.KaldirmaBetigi() : Sihirbaz.KurulumBetigi();
            if (betik == null) return 2;
            Sihirbaz.DilBelirle(args);
            ProcessStartInfo psi = Sihirbaz.PowerShell(betik, (kaldir ? "-GezginYok" : "") + " -Dil " + Sihirbaz.DilKodu);
            psi.RedirectStandardOutput = psi.RedirectStandardError = false;
            Process p = Process.Start(psi);
            p.WaitForExit();
            return p.ExitCode;
        }

        Sihirbaz.DilBelirle(args);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new Sihirbaz(kaldir));
        return 0;
    }

    static bool Var(string[] args, string ad)
    {
        foreach (string a in args) if (string.Equals(a, ad, StringComparison.OrdinalIgnoreCase)) return true;
        return false;
    }
}

class Sihirbaz : Form
{
    public static readonly string Motor =
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".dosya-donusturucu");
    const string KaldirmaAnahtari = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\DosyaDonusturucu";
    // ------------------------------------------------------------------ dil (Türkçe / English)
    public static bool En;
    public static string DilKodu { get { return En ? "en" : "tr"; } }
    static string T(string tr, string en) { return En ? en : tr; }
    static string Ad { get { return T("Dosya Dönüştürücü", "File Converter"); } }

    // Öncelik: /dil:en komutu > daha önce seçilen dil (ayarlar.json) > Windows'un dili
    public static void DilBelirle(string[] args)
    {
        foreach (string a in args)
            if (a.StartsWith("/dil:", StringComparison.OrdinalIgnoreCase)) { En = a.Substring(5).ToLower() == "en"; return; }
        try
        {
            string j = File.ReadAllText(Path.Combine(Motor, "ayarlar.json"), Encoding.UTF8);
            Match m = Regex.Match(j, "\"dil\"\\s*:\\s*\"(\\w+)\"");
            if (m.Success) { En = m.Groups[1].Value == "en"; return; }
        }
        catch { }
        En = System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName != "tr";
    }
    const string Surum = "1.0.0";

    static readonly Color Sari = Color.FromArgb(253, 226, 0);
    static readonly Color Siyah = Color.FromArgb(17, 17, 17);
    static readonly Color AltZemin = Color.FromArgb(240, 240, 240);
    const int G = 660, Y = 400, ALT = 52;

    Image logo;
    Panel karsilama, bilesenler, hazir, kuruluyor, bitti, kaldirOnay;
    Panel[] sayfalar;
    Button geri, ileri, iptal;

    // karşılama
    Label karsilamaBaslik, karsilamaMetin;
    RadioButton secOnar, secKaldir;
    // bileşenler
    CheckBox cMenu, cKlasik, cBaslangic, cModel, cMasaustu, cBaslat;
    // hazır
    TextBox ozet;
    // kuruluyor
    Label kurBaslik, kurAlt, durum;
    ProgressBar cubuk;
    Button ayrinti;
    TextBox gunluk;
    // bitti
    Label bittiBaslik, bittiMetin;
    CheckBox cKilavuz, cDene;

    bool kaldirmaModu, kurulu, calisiyor, basarili;
    Process surec;
    Timer zamanlayici;
    double deger, hedefAlt, hedefUst;
    int toplamAdim = 6;
    string sonHata = "";

    public Sihirbaz(bool kaldir)
    {
        kaldirmaModu = kaldir;
        kurulu = Registry.CurrentUser.OpenSubKey(KaldirmaAnahtari) != null;

        Text = Ad + " Kurulum";
        AutoScaleDimensions = new SizeF(96F, 96F);
        AutoScaleMode = AutoScaleMode.Dpi;
        Font = new Font("Segoe UI", 9F);
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(G, Y + ALT);
        BackColor = Color.White;
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream("logo.png");
        if (s != null) logo = Image.FromStream(s);

        zamanlayici = new Timer { Interval = 120 };
        zamanlayici.Tick += delegate { IlerlemeAdimi(); };
        Kur();
        Goster(kaldirmaModu ? kaldirOnay : karsilama);
    }

    // Tüm sayfaları etkin dilde oluşturur (dil değişince yeniden çağrılır)
    void Kur()
    {
        SuspendLayout();
        foreach (Control c in new System.Collections.ArrayList(Controls)) { Controls.Remove(c); c.Dispose(); }
        Text = Ad + T(" Kurulum", " Setup");
        AltCubukKur();
        karsilama = KarsilamaSayfasi();
        bilesenler = BilesenSayfasi();
        hazir = HazirSayfasi();
        kuruluyor = KurulumSayfasi();
        bitti = BittiSayfasi();
        kaldirOnay = KaldirOnaySayfasi();
        sayfalar = new Panel[] { karsilama, bilesenler, hazir, kuruluyor, bitti, kaldirOnay };
        foreach (Panel p in sayfalar) Controls.Add(p);
        ResumeLayout();
    }

    // Karşılama sayfasındaki dil seçimi
    void DilSecici(Panel p)
    {
        if (karsilamaMetin.Bottom > 350) karsilamaMetin.Height = 350 - karsilamaMetin.Top;
        Label l = Yazi(p, "Dil / Language:", 228, 362, 100, 20);
        l.ForeColor = Color.DimGray;
        ComboBox cb = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Location = new Point(330, 359), Size = new Size(130, 24) };
        cb.Items.AddRange(new object[] { "Türkçe", "English" });
        cb.SelectedIndex = En ? 1 : 0;
        cb.SelectedIndexChanged += delegate
        {
            bool yeni = cb.SelectedIndex == 1;
            if (yeni == En) return;
            En = yeni;
            BeginInvoke((MethodInvoker)delegate { Kur(); Goster(karsilama); });
        };
        p.Controls.Add(cb);
        cb.BringToFront();
        l.BringToFront();
    }

    // ------------------------------------------------------------------ yerleşim yardımcıları
    Panel YeniSayfa()
    {
        return new Panel { Location = new Point(0, 0), Size = new Size(G, Y), BackColor = Color.White, Visible = false };
    }

    Label Yazi(Control ust, string metin, int x, int y, int w, int h, float boy = 9F, FontStyle stil = FontStyle.Regular)
    {
        Label l = new Label { Text = metin, Location = new Point(x, y), Size = new Size(w, h), BackColor = Color.Transparent };
        l.Font = new Font(stil == FontStyle.Bold ? "Segoe UI Semibold" : "Segoe UI", boy, stil == FontStyle.Bold ? FontStyle.Regular : stil);
        ust.Controls.Add(l);
        return l;
    }

    // Karşılama ve bitiş sayfaları: solda sarı bant ve büyük logo (oyun kurulumlarındaki gibi)
    Panel BantliSayfa(out Label baslik, out Label metin)
    {
        Panel p = YeniSayfa();
        Panel bant = new Panel { Location = new Point(0, 0), Size = new Size(200, Y), BackColor = Sari };
        bant.Paint += delegate (object o, PaintEventArgs e)
        {
            e.Graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            int w = bant.ClientSize.Width, h = bant.ClientSize.Height;
            int b = (int)(w * 0.72);
            if (logo != null) e.Graphics.DrawImage(logo, (w - b) / 2, (int)(h * 0.26), b, b);
            using (Font f = new Font("Segoe UI Black", 11F))
            using (SolidBrush fr = new SolidBrush(Siyah))
            {
                StringFormat sf = new StringFormat { Alignment = StringAlignment.Center };
                e.Graphics.DrawString(T("DOSYA\nDÖNÜŞTÜRÜCÜ", "FILE\nCONVERTER"), f, fr, new RectangleF(0, h * 0.26f + b + h * 0.04f, w, h * 0.2f), sf);
            }
            using (Pen kalem = new Pen(Siyah, Math.Max(2, w / 60)))
                e.Graphics.DrawLine(kalem, w - 1, 0, w - 1, h);
        };
        p.Controls.Add(bant);
        baslik = Yazi(p, "", 224, 26, 410, 70, 15F, FontStyle.Bold);
        metin = Yazi(p, "", 226, 104, 405, 280);
        return p;
    }

    // İç sayfalar: üstte beyaz başlık şeridi ve küçük logo
    Panel BaslikliSayfa(string baslik, string alt, out Label lb, out Label la)
    {
        Panel p = YeniSayfa();
        Panel serit = new Panel { Location = new Point(0, 0), Size = new Size(G, 62), BackColor = Color.White };
        lb = Yazi(serit, baslik, 22, 11, 540, 22, 10F, FontStyle.Bold);
        la = Yazi(serit, alt, 38, 33, 540, 20);
        PictureBox pb = new PictureBox { Image = logo, SizeMode = PictureBoxSizeMode.Zoom, Location = new Point(G - 62, 9), Size = new Size(44, 44) };
        serit.Controls.Add(pb);
        p.Controls.Add(serit);
        p.Controls.Add(new Label { BorderStyle = BorderStyle.Fixed3D, Location = new Point(0, 62), Size = new Size(G, 2) });
        return p;
    }

    void AltCubukKur()
    {
        Panel alt = new Panel { Location = new Point(0, Y), Size = new Size(G, ALT), BackColor = AltZemin };
        alt.Controls.Add(new Label { BorderStyle = BorderStyle.Fixed3D, Location = new Point(0, 0), Size = new Size(G, 2) });
        Label marka = new Label { Text = Ad + " " + Surum, ForeColor = Color.Gray, Location = new Point(14, 19), Size = new Size(200, 18) };
        alt.Controls.Add(marka);
        geri = new Button { Text = T("< Geri", "< Back"), Location = new Point(G - 286, 13), Size = new Size(84, 27) };
        ileri = new Button { Text = T("İleri >", "Next >"), Location = new Point(G - 198, 13), Size = new Size(84, 27) };
        iptal = new Button { Text = T("İptal", "Cancel"), Location = new Point(G - 100, 13), Size = new Size(84, 27) };
        geri.Click += delegate { GeriGit(); };
        ileri.Click += delegate { IleriGit(); };
        iptal.Click += delegate { Close(); };
        alt.Controls.AddRange(new Control[] { geri, ileri, iptal });
        Controls.Add(alt);
        AcceptButton = ileri;
    }

    // ------------------------------------------------------------------ sayfalar
    Panel KarsilamaSayfasi()
    {
        Panel p = BantliSayfa(out karsilamaBaslik, out karsilamaMetin);
        if (kurulu)
        {
            karsilamaBaslik.Text = T(Ad + " zaten kurulu", Ad + " is already installed");
            karsilamaMetin.Text = T("Bu bilgisayarda " + Ad + " kurulu. Ne yapmak istersiniz?",
                Ad + " is installed on this computer. What would you like to do?");
            karsilamaMetin.Height = 40;
            secOnar = new RadioButton { Text = T("Güncelle / onar  (ayarlarınız ve temalarınız korunur)", "Update / repair  (your settings and themes are kept)"), Location = new Point(228, 150), Size = new Size(400, 24), Checked = true };
            secKaldir = new RadioButton { Text = T("Bilgisayardan kaldır", "Uninstall from this computer"), Location = new Point(228, 180), Size = new Size(400, 24) };
            p.Controls.Add(secOnar);
            p.Controls.Add(secKaldir);
        }
        else
        {
            karsilamaBaslik.Text = T(Ad + " Kurulum Sihirbazına Hoş Geldiniz", "Welcome to the " + Ad + " Setup Wizard");
            karsilamaMetin.Text = En ?
                "This wizard will install " + Ad + " on your computer.\n\n" +
                "After setup:\n" +
                "   •  Right-click any file to get a \"Convert\" menu\n" +
                "   •  Select files and press Ctrl+Alt+D for a round menu\n" +
                "   •  Convert images, video, audio, Word, Excel, PDF and ZIP\n" +
                "   •  Background removal runs entirely on your computer\n\n" +
                "Setup downloads the required parts from the internet (a few minutes the first time).\n\n" +
                "Click Next to continue." :
                "Bu sihirbaz " + Ad + " programını bilgisayarınıza kuracak.\n\n" +
                "Kurulumdan sonra:\n" +
                "   •  Dosyalara sağ tıklayınca \"Dönüştür\" menüsü çıkar\n" +
                "   •  Dosyaları seçip Ctrl+Alt+D'ye basınca yuvarlak menü açılır\n" +
                "   •  Resim, video, ses, Word, Excel, PDF ve ZIP işlemleri yapılır\n" +
                "   •  Arka plan silme tamamen bilgisayarınızda çalışır\n\n" +
                "Kurulum internete bağlanıp gerekli parçaları indirir (ilk seferde birkaç dakika sürebilir).\n\n" +
                "Devam etmek için İleri'ye tıklayın.";
        }
        DilSecici(p);
        return p;
    }

    Panel BilesenSayfasi()
    {
        Label a, b;
        Panel p = BaslikliSayfa(T("Bileşenleri seçin", "Choose components"), T("Hangi özelliklerin kurulacağını seçin.", "Choose which features to install."), out a, out b);
        Yazi(p, T("Kurmak istediğiniz bileşenleri işaretleyin, ardından İleri'ye tıklayın.", "Check the components you want to install, then click Next."), 30, 80, 600, 20);
        int y = 112;
        cMenu = Kutu(p, T("Sağ tık menüsüne \"Dönüştür\" ekle  (76 dosya türü)", "Add \"Convert\" to the right-click menu  (76 file types)"), ref y, true);
        cMenu.Enabled = false;
        cKlasik = Kutu(p, T("Klasik (tam) sağ tık menüsünü aç  —  \"Daha fazla seçenek\" demeye gerek kalmaz", "Turn on the classic (full) right-click menu  —  no need for \"Show more options\""), ref y, true);
        cBaslangic = Kutu(p, T("Ctrl+Alt+D kısayol tuşunu Windows açılışında başlat", "Start the Ctrl+Alt+D hotkey with Windows"), ref y, true);
        cModel = Kutu(p, T("Arka plan silme modelini şimdi indir  (~170 MB)", "Download the background removal model now  (~170 MB)"), ref y, true);
        cMasaustu = Kutu(p, T("Masaüstüne kısayol oluştur", "Create a desktop shortcut"), ref y, true);
        cBaslat = Kutu(p, T("Başlat menüsüne ekle", "Add to the Start menu"), ref y, true);
        Yazi(p, T("Gereken disk alanı: yaklaşık 1,2 GB", "Disk space required: about 1.2 GB"), 30, y + 18, 600, 20).ForeColor = Color.DimGray;
        return p;
    }

    CheckBox Kutu(Panel p, string metin, ref int y, bool secili)
    {
        CheckBox c = new CheckBox { Text = metin, Location = new Point(34, y), Size = new Size(590, 24), Checked = secili };
        p.Controls.Add(c);
        y += 32;
        return c;
    }

    Panel HazirSayfasi()
    {
        Label a, b;
        Panel p = BaslikliSayfa(T("Kuruluma hazır", "Ready to install"), T(Ad + " bilgisayarınıza kurulmaya hazır.", Ad + " is ready to be installed."), out a, out b);
        Yazi(p, T("Kuruluma başlamak için Kur'a tıklayın. Bir ayarı değiştirmek için Geri'ye tıklayın.", "Click Install to begin. Click Back to change a setting."), 30, 80, 600, 20);
        ozet = new TextBox
        {
            Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, BackColor = Color.White,
            Location = new Point(32, 110), Size = new Size(596, 270), Font = new Font("Segoe UI", 9F)
        };
        p.Controls.Add(ozet);
        return p;
    }

    Panel KurulumSayfasi()
    {
        Panel p = BaslikliSayfa(T("Kuruluyor", "Installing"), T("Lütfen " + Ad + " kurulurken bekleyin.", "Please wait while " + Ad + " is installed."), out kurBaslik, out kurAlt);
        durum = Yazi(p, T("Hazırlanıyor...", "Preparing..."), 30, 88, 600, 20);
        cubuk = new ProgressBar { Location = new Point(32, 114), Size = new Size(596, 22), Maximum = 1000, Style = ProgressBarStyle.Continuous };
        p.Controls.Add(cubuk);
        ayrinti = new Button { Text = T("Ayrıntıları göster", "Show details"), Location = new Point(32, 150), Size = new Size(140, 27) };
        ayrinti.Click += delegate
        {
            gunluk.Visible = !gunluk.Visible;
            ayrinti.Text = gunluk.Visible ? T("Ayrıntıları gizle", "Hide details") : T("Ayrıntıları göster", "Show details");
        };
        p.Controls.Add(ayrinti);
        gunluk = new TextBox
        {
            Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Visible = false,
            BackColor = Color.FromArgb(24, 24, 24), ForeColor = Color.FromArgb(220, 220, 220),
            Font = new Font("Consolas", 8.5F), Location = new Point(32, 186), Size = new Size(596, 196)
        };
        p.Controls.Add(gunluk);
        return p;
    }

    Panel BittiSayfasi()
    {
        Panel p = BantliSayfa(out bittiBaslik, out bittiMetin);
        cKilavuz = new CheckBox { Text = T("Kullanım kılavuzunu aç", "Open the user guide"), Location = new Point(228, 300), Size = new Size(400, 24), Checked = false };
        cDene = new CheckBox { Text = T(Ad + "'yü şimdi dene (dosya seç)", "Try " + Ad + " now (choose files)"), Location = new Point(228, 328), Size = new Size(400, 24), Checked = true };
        p.Controls.Add(cKilavuz);
        p.Controls.Add(cDene);
        return p;
    }

    Panel KaldirOnaySayfasi()
    {
        Label lb, lm;
        Panel p = BantliSayfa(out lb, out lm);
        lb.Text = T(Ad + " kaldırılsın mı?", "Uninstall " + Ad + "?");
        lm.Text = En ?
            "The following will be removed from your computer:\n\n" +
            "   •  The \"Convert\" right-click menu\n" +
            "   •  The Ctrl+Alt+D hotkey, desktop and Start menu shortcuts\n" +
            "   •  Program files, Python packages and the background model\n" +
            "   •  Settings and the entry in Installed apps\n\n" +
            "Your converted files and the program folder on your desktop are not touched.\n\n" +
            "Click Uninstall to continue." :
            "Şunlar bilgisayarınızdan silinecek:\n\n" +
            "   •  Sağ tık \"Dönüştür\" menüsü\n" +
            "   •  Ctrl+Alt+D kısayolu, masaüstü ve Başlat menüsü kısayolları\n" +
            "   •  Program dosyaları, Python paketleri ve arka plan modeli\n" +
            "   •  Ayarlar ve Uygulamalar listesindeki kayıt\n\n" +
            "Dönüştürdüğünüz dosyalara ve masaüstündeki program klasörüne dokunulmaz.\n\n" +
            "Devam etmek için Kaldır'a tıklayın.";
        return p;
    }

    // ------------------------------------------------------------------ gezinme
    Panel Gorunen()
    {
        foreach (Panel p in sayfalar) if (p.Visible) return p;
        return null;
    }

    void Goster(Panel hedef)
    {
        foreach (Panel p in sayfalar) p.Visible = p == hedef;
        geri.Visible = hedef == bilesenler || hedef == hazir;
        geri.Enabled = true;
        ileri.Enabled = true;
        iptal.Enabled = true;
        iptal.Visible = hedef != bitti;
        string sonraki = T("İleri >", "Next >");
        if (hedef == karsilama) ileri.Text = sonraki;
        else if (hedef == bilesenler) ileri.Text = sonraki;
        else if (hedef == hazir) { ileri.Text = T("Kur", "Install"); OzetYaz(); }
        else if (hedef == kaldirOnay) { ileri.Text = T("Kaldır", "Uninstall"); geri.Visible = false; }
        else if (hedef == kuruluyor) { ileri.Text = sonraki; ileri.Enabled = false; geri.Visible = false; }
        else if (hedef == bitti) ileri.Text = T("Bitir", "Finish");
        ileri.Focus();
    }

    void GeriGit()
    {
        Panel s = Gorunen();
        if (s == bilesenler) Goster(karsilama);
        else if (s == hazir) Goster(bilesenler);
    }

    void IleriGit()
    {
        Panel s = Gorunen();
        if (s == karsilama)
        {
            if (kurulu && secKaldir != null && secKaldir.Checked) { kaldirmaModu = true; Goster(kaldirOnay); }
            else Goster(bilesenler);
        }
        else if (s == bilesenler) Goster(hazir);
        else if (s == hazir) Baslat(false);
        else if (s == kaldirOnay) Baslat(true);
        else if (s == bitti) Bitir();
    }

    void OzetYaz()
    {
        StringBuilder b = new StringBuilder();
        b.AppendLine(T("Kurulum yeri:", "Install location:"));
        b.AppendLine("      " + Motor);
        b.AppendLine();
        b.AppendLine(T("Tema resimleri ve kılavuz:", "Theme pictures and guide:"));
        b.AppendLine("      " + KaynakKlasor());
        b.AppendLine();
        b.AppendLine(T("Seçilen bileşenler:", "Selected components:"));
        foreach (CheckBox c in new[] { cMenu, cKlasik, cBaslangic, cModel, cMasaustu, cBaslat })
            if (c.Checked) b.AppendLine("      " + c.Text.Split(new[] { "  " }, StringSplitOptions.None)[0]);
        b.AppendLine();
        b.AppendLine(T("Python 3.12 bilgisayarda yoksa yalnızca bu kullanıcı için kurulur.", "If Python 3.12 is missing, it is installed for this user only."));
        b.AppendLine(T("Kurulumun sonunda Gezgin bir kez yeniden başlatılır (açık klasör pencereleri kapanır).", "File Explorer restarts once at the end (open folder windows will close)."));
        b.AppendLine(T("Dil: Türkçe  (programda yuvarlak menüde L tuşuyla değiştirilebilir)", "Language: English  (can be changed later with the L key in the round menu)"));
        ozet.Text = b.ToString();
        ozet.Select(0, 0);
    }

    // ------------------------------------------------------------------ betikleri bulma ve çalıştırma
    static string ExeKlasoru { get { return Path.GetDirectoryName(Application.ExecutablePath); } }

    static string KaynakKlasor()
    {
        if (File.Exists(Path.Combine(ExeKlasoru, @"kurulum\kur.ps1"))) return ExeKlasoru;
        try
        {
            string k = File.ReadAllText(Path.Combine(Motor, "kaynak.txt"), Encoding.UTF8).Trim().TrimStart('﻿');
            if (File.Exists(Path.Combine(k, @"kurulum\kur.ps1"))) return k;
        }
        catch { }
        return ExeKlasoru;
    }

    public static string KurulumBetigi()
    {
        string b = Path.Combine(KaynakKlasor(), @"kurulum\kur.ps1");
        return File.Exists(b) ? b : null;
    }

    public static string KaldirmaBetigi()
    {
        foreach (string b in new[] {
            Path.Combine(ExeKlasoru, "kaldir.ps1"),
            Path.Combine(ExeKlasoru, @"kurulum\kaldir.ps1"),
            Path.Combine(Motor, @"kurulum\kaldir.ps1"),
            Path.Combine(KaynakKlasor(), @"kurulum\kaldir.ps1") })
            if (File.Exists(b)) return b;
        return null;
    }

    public static ProcessStartInfo PowerShell(string betik, string ekler)
    {
        return new ProcessStartInfo("powershell.exe",
            "-NoProfile -ExecutionPolicy Bypass -File \"" + betik + "\" " + ekler + " -Dil " + DilKodu)
        {
            UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardOutput = true, RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8,
            WorkingDirectory = Path.GetDirectoryName(betik)
        };
    }

    void Baslat(bool kaldir)
    {
        kaldirmaModu = kaldir;
        string betik = kaldir ? KaldirmaBetigi() : KurulumBetigi();
        if (betik == null)
        {
            MessageBox.Show(this, (kaldir ? "kaldir.ps1" : "kur.ps1") + T(" bulunamadı.\n\nZIP dosyasını önce bir klasöre çıkarın (sağ tık → Tümünü ayıkla), " +
                "sonra Kurulum.exe'yi o klasörün içinden çalıştırın.", " was not found.\n\nExtract the ZIP to a folder first (right-click → Extract All), " +
                "then run Kurulum.exe from inside that folder."),
                Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }
        string ekler = "";
        if (!kaldir)
        {
            if (!cKlasik.Checked) ekler += " -KlasikMenuYok";
            if (!cBaslangic.Checked) ekler += " -BaslangicYok";
            if (!cModel.Checked) ekler += " -ModelYok";
            if (cMasaustu.Checked) ekler += " -Masaustu";
            if (!cBaslat.Checked) ekler += " -BaslatYok";
        }
        toplamAdim = kaldir ? 3 : 6;
        kurBaslik.Text = kaldir ? T("Kaldırılıyor", "Uninstalling") : T("Kuruluyor", "Installing");
        kurAlt.Text = kaldir ? T("Lütfen " + Ad + " kaldırılırken bekleyin.", "Please wait while " + Ad + " is uninstalled.")
                             : T("Lütfen " + Ad + " kurulurken bekleyin.", "Please wait while " + Ad + " is installed.");
        Goster(kuruluyor);
        gunluk.Clear();
        deger = 0; hedefAlt = 0; hedefUst = 100.0 / toplamAdim;
        cubuk.Value = 0;
        calisiyor = true;

        surec = new Process { StartInfo = PowerShell(betik, ekler), EnableRaisingEvents = true };
        surec.OutputDataReceived += delegate (object o, DataReceivedEventArgs e) { if (e.Data != null) UI(delegate { Satir(e.Data, false); }); };
        surec.ErrorDataReceived += delegate (object o, DataReceivedEventArgs e) { if (e.Data != null) UI(delegate { Satir(e.Data, true); }); };
        surec.Exited += delegate { UI(Bitti); };
        try
        {
            surec.Start();
            surec.BeginOutputReadLine();
            surec.BeginErrorReadLine();
            zamanlayici.Start();
        }
        catch (Exception ex)
        {
            calisiyor = false;
            sonHata = ex.Message;
            Bitti();
        }
    }

    void UI(MethodInvoker m)
    {
        if (IsDisposed) return;
        try { BeginInvoke(m); } catch { }
    }

    static readonly Regex AdimDeseni = new Regex(@"^\s*\[(\d+)/(\d+)\]\s*(.*)$");

    void Satir(string s, bool hata)
    {
        gunluk.AppendText(s + Environment.NewLine);
        Match m = AdimDeseni.Match(s);
        if (m.Success)
        {
            int n = int.Parse(m.Groups[1].Value), t = int.Parse(m.Groups[2].Value);
            toplamAdim = t;
            hedefAlt = 100.0 * (n - 1) / t;
            hedefUst = 100.0 * n / t;
            if (deger < hedefAlt) deger = hedefAlt;
            durum.Text = m.Groups[3].Value;
        }
        if (hata && s.Trim().Length > 0 && !s.StartsWith("At ") && !s.StartsWith("+ ") && !s.Contains("CategoryInfo") && !s.Contains("FullyQualifiedErrorId"))
            sonHata = s.Trim();
    }

    void IlerlemeAdimi()
    {
        deger += (hedefUst - 0.4 - deger) * 0.025;   // adım bitene kadar yavaşça ilerle
        if (deger > hedefUst) deger = hedefUst;
        cubuk.Value = Math.Max(0, Math.Min(1000, (int)(deger * 10)));
    }

    void Bitti()
    {
        zamanlayici.Stop();
        calisiyor = false;
        int kod = -1;
        try { if (surec != null) kod = surec.ExitCode; } catch { }
        basarili = kod == 0;
        if (basarili)
        {
            cubuk.Value = 1000;
            durum.Text = T("Tamamlandı.", "Completed.");
            Timer t = new Timer { Interval = 600 };
            t.Tick += delegate { t.Stop(); BasariSayfasi(); };
            t.Start();
            return;
        }
        kurBaslik.Text = kaldirmaModu ? T("Kaldırma tamamlanamadı", "Uninstall failed") : T("Kurulum tamamlanamadı", "Setup failed");
        kurAlt.Text = T("Bir sorun oluştu. Ayrıntılar aşağıda.", "Something went wrong. Details below.");
        durum.Text = sonHata.Length > 0 ? sonHata : T("Bilinmeyen hata (çıkış kodu " + kod + ").", "Unknown error (exit code " + kod + ").");
        durum.ForeColor = Color.Firebrick;
        durum.Height = 40;
        gunluk.Visible = true;
        ayrinti.Text = T("Ayrıntıları gizle", "Hide details");
        ileri.Text = T("Kapat", "Close");
        ileri.Enabled = true;
        iptal.Visible = false;
        ileri.Click -= IleriKapat;
        ileri.Click += IleriKapat;
    }

    void IleriKapat(object o, EventArgs e) { if (!basarili && Gorunen() == kuruluyor) Close(); }

    void BasariSayfasi()
    {
        if (kaldirmaModu)
        {
            bittiBaslik.Text = T(Ad + " kaldırıldı", Ad + " was uninstalled");
            bittiMetin.Text = En ? Ad + " was removed from your computer.\n\n" +
                "Your converted files were not touched. You can delete the program folder on your desktop if you like; " +
                "to reinstall, just run Kurulum.exe from there.\n\nClick Finish to close." :
                Ad + " bilgisayarınızdan kaldırıldı.\n\n" +
                "Dönüştürdüğünüz dosyalara dokunulmadı. Masaüstündeki program klasörünü isterseniz silebilirsiniz; " +
                "programı yeniden kurmak için oradaki Kurulum.exe'yi çalıştırmanız yeterli.\n\nKapatmak için Bitir'e tıklayın.";
            cKilavuz.Visible = cDene.Visible = false;
        }
        else
        {
            bittiBaslik.Text = T(Ad + " kurulumu tamamlandı", Ad + " setup is complete");
            bittiMetin.Text = En ? Ad + " is installed on your computer.\n\n" +
                "   •  Right-click a file  →  Convert\n" +
                "   •  Or select files and press Ctrl+Alt+D\n" +
                "   •  In the round menu, click the centre or press Tab to change theme\n" +
                (cMasaustu.Checked ? "   •  You can also drop files onto the desktop icon\n" : "") +
                "\nClick Finish to close." :
                Ad + " bilgisayarınıza kuruldu.\n\n" +
                "   •  Bir dosyaya sağ tıklayın  →  Dönüştür\n" +
                "   •  Ya da dosyaları seçip Ctrl+Alt+D'ye basın\n" +
                "   •  Yuvarlak menüde ortaya tıklamak ya da Tab temayı değiştirir\n" +
                (cMasaustu.Checked ? "   •  Masaüstündeki simgeye dosya da sürükleyebilirsiniz\n" : "") +
                "\nKapatmak için Bitir'e tıklayın.";
        }
        Goster(bitti);
    }

    void Bitir()
    {
        if (basarili && !kaldirmaModu)
        {
            try
            {
                if (cKilavuz.Checked)
                {
                    string k = Path.Combine(KaynakKlasor(), En ? "README.md" : "README.tr.md");
                    if (!File.Exists(k)) k = Path.Combine(KaynakKlasor(), "README.md");
                    if (File.Exists(k)) Process.Start(new ProcessStartInfo("notepad.exe", "\"" + k + "\""));
                }
                if (cDene.Checked)
                {
                    string pyw = Path.Combine(Motor, @"venv\Scripts\pythonw.exe");
                    string uyg = Path.Combine(Motor, "uygulama");
                    Process.Start(new ProcessStartInfo(pyw, "\"" + Path.Combine(uyg, "kisayol.pyw") + "\" --sec") { WorkingDirectory = uyg });
                }
            }
            catch { }
        }
        Close();
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        if (calisiyor)
        {
            DialogResult r = MessageBox.Show(this, En ? (kaldirmaModu ? "Stop the uninstall?" : "Stop setup?") + "\n\nYou can finish later by running Kurulum.exe again."
                : (kaldirmaModu ? "Kaldırma" : "Kurulum") + " yarıda kesilsin mi?\n\nDaha sonra Kurulum.exe'yi yeniden çalıştırarak tamamlayabilirsiniz.",
                Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2);
            if (r != DialogResult.Yes) { e.Cancel = true; return; }
            try { Process.Start(new ProcessStartInfo("taskkill", "/T /F /PID " + surec.Id) { CreateNoWindow = true, UseShellExecute = false }).WaitForExit(); } catch { }
            calisiyor = false;
        }
        else if (Gorunen() != bitti && !(Gorunen() == kuruluyor && !basarili))
        {
            DialogResult r = MessageBox.Show(this, En ? (kaldirmaModu ? "Exit the uninstaller?" : "Exit setup?")
                : (kaldirmaModu ? "Kaldırma işleminden" : "Kurulumdan") + " çıkmak istiyor musunuz?",
                Text, MessageBoxButtons.YesNo, MessageBoxIcon.Question, MessageBoxDefaultButton.Button2);
            if (r != DialogResult.Yes) { e.Cancel = true; return; }
        }
        base.OnFormClosing(e);
    }
}
