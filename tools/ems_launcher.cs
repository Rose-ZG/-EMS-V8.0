using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

internal static class EmsLauncher
{
    [STAThread]
    private static int Main(string[] args)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(root, ".venv", "Scripts", "python.exe");
        string entry = Path.Combine(root, "main.py");
        bool check = args.Length == 1 && args[0] == "--check";
        try
        {
            if (!File.Exists(entry) || !File.Exists(python))
            {
                throw new FileNotFoundException(
                    "请将 EMS.exe 放在项目根目录，并在该目录的 .venv 中安装 requirements.txt。");
            }

            Directory.CreateDirectory(Path.Combine(root, "temp"));
            string command = check
                ? "-c \"import main; print('EMS imports OK')\""
                : "-c \"import sys, runpy; sys.stdout = sys.stderr = open('temp/launcher.log', 'w', encoding='utf-8', buffering=1); runpy.run_path('main.py', run_name='__main__')\"";
            var settings = new ProcessStartInfo(python, command);
            settings.WorkingDirectory = root;
            settings.UseShellExecute = false;
            settings.CreateNoWindow = true;
            using (Process app = Process.Start(settings))
            {
                app.WaitForExit();
                if (app.ExitCode != 0 && !check)
                {
                    MessageBox.Show("启动失败，详情见 temp\\launcher.log。", "EMS 居家守护",
                        MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
                return app.ExitCode;
            }
        }
        catch (Exception error)
        {
            if (!check)
            {
                MessageBox.Show(error.Message, "EMS 居家守护",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            return 1;
        }
    }
}
