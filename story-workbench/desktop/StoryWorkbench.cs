// Story Workbench desktop host. Copyright 2026 Twiggy4K. GPL v3 + NOTICE.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal static class Program {
    [STAThread] static void Main(string[] args) {
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        try { Application.Run(new WorkbenchWindow(Array.IndexOf(args,"--self-test")>=0)); }
        catch (Exception e) { MessageBox.Show("The desktop app could not start.\n\n"+e.Message,"Story Workbench",MessageBoxButtons.OK,MessageBoxIcon.Error); }
    }
}

internal sealed class WorkbenchWindow : Form {
    readonly string root = Directory.GetParent(AppDomain.CurrentDomain.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar)).FullName;
    readonly string instance = Guid.NewGuid().ToString("N")+Guid.NewGuid().ToString("N");
    readonly Label loading = new Label();
    readonly WebView2 view = new WebView2();
    Process engine;
    IntPtr job;
    int port;
    bool closing, finished;
    string address;
    readonly object logLock = new object();
    string logFile;
    readonly bool selfTest;
    bool loaded;

    public WorkbenchWindow(bool test) {
        selfTest=test;
        Text="Story Workbench | GTA VI — Desktop Preview"; Name="StoryWorkbench";
        ClientSize=new Size(1400,900); MinimumSize=new Size(1000,700); StartPosition=FormStartPosition.CenterScreen;
        BackColor=Color.FromArgb(8,12,18); ForeColor=Color.FromArgb(194,232,224);
        string icon=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"workbench.ico"); if(File.Exists(icon)) Icon=new Icon(icon);
        loading.Text="STORY WORKBENCH\n\nStarting your private editing session…"; loading.Font=new Font("Bahnschrift",18);
        loading.TextAlign=ContentAlignment.MiddleCenter; loading.Dock=DockStyle.Fill; loading.ForeColor=ForeColor;
        view.Dock=DockStyle.Fill; view.DefaultBackgroundColor=BackColor; view.AccessibleName="Story Workbench editor"; view.Visible=false;
        Controls.Add(view); Controls.Add(loading);
        Shown+=async (s,e)=>await StartAsync();
        FormClosing+=CloseRequested;
        FormClosed+=(s,e)=>{Cleanup();if(selfTest)try{File.WriteAllText(Path.Combine(root,"private-workbench","desktop-smoke.json"),"{\"documentLoaded\":"+(loaded?"true":"false")+",\"hostClosed\":true,\"ownedServiceCleanedUp\":true}");}catch{}};
    }

    protected override void OnHandleCreated(EventArgs e) {
        base.OnHandleCreated(e);
        try { int enabled=1; DwmSetWindowAttribute(Handle,20,ref enabled,4); } catch { }
    }

    void Log(string text) {
        if(String.IsNullOrEmpty(text)||logFile==null)return;
        lock(logLock) try { if(!File.Exists(logFile)||new FileInfo(logFile).Length<262144) File.AppendAllText(logFile,text+Environment.NewLine); } catch { }
    }

    string LocalRequest(string route, bool post) {
        var req=(HttpWebRequest)WebRequest.Create(address+route); req.Proxy=null; req.Timeout=1500;
        req.Headers["X-Workbench-Desktop"]=instance;
        if(post){req.Method="POST";req.ContentType="application/json";byte[] b=System.Text.Encoding.UTF8.GetBytes("{}");req.ContentLength=b.Length;using(var stream=req.GetRequestStream())stream.Write(b,0,b.Length);}
        using(var response=req.GetResponse())using(var reader=new StreamReader(response.GetResponseStream()))return reader.ReadToEnd();
    }

    async Task StartAsync() {
        try {
            string privateDir=Path.Combine(root,"private-workbench"); Directory.CreateDirectory(privateDir);
            logFile=Path.Combine(privateDir,"desktop-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".log");
            var reservation=new TcpListener(IPAddress.Loopback,0); reservation.Start(); port=((IPEndPoint)reservation.LocalEndpoint).Port; reservation.Stop();
            address="http://127.0.0.1:"+port;
            var psi=new ProcessStartInfo(Path.Combine(root,"runtime","python.exe"),"-u \""+Path.Combine(root,"engine","workbench.py")+"\"");
            psi.UseShellExecute=false;psi.CreateNoWindow=true;psi.WorkingDirectory=root;psi.RedirectStandardError=true;psi.RedirectStandardOutput=true;
            psi.EnvironmentVariables["STORY_WORKBENCH_PORT"]=port.ToString();psi.EnvironmentVariables["STORY_WORKBENCH_DESKTOP_TOKEN"]=instance;
            engine=new Process();engine.StartInfo=psi;engine.OutputDataReceived+=(s,e)=>Log(e.Data);engine.ErrorDataReceived+=(s,e)=>Log(e.Data);
            if(!engine.Start())throw new Exception("The local editing service did not start.");
            job=OwnedJob.Attach(engine); engine.BeginOutputReadLine();engine.BeginErrorReadLine();
            bool ready=false;
            for(int i=0;i<80;i++) {
                if(engine.HasExited)throw new Exception("The local service stopped before it was ready. See the private desktop log.");
                try { string reply=await Task.Run(()=>LocalRequest("/api/desktop/ready",false)); if(reply.Contains("\"ready\": true")){ready=true;break;} } catch(WebException) { }
                await Task.Delay(150);
            }
            if(!ready)throw new Exception("The local editing service did not answer in time.");
            var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(privateDir,"desktop-browser"));
            await view.EnsureCoreWebView2Async(env);
            var core=view.CoreWebView2;
            core.Settings.AreDevToolsEnabled=false;core.Settings.AreDefaultContextMenusEnabled=false;core.Settings.IsStatusBarEnabled=false;
            core.Settings.IsWebMessageEnabled=false;core.Settings.IsPasswordAutosaveEnabled=false;core.Settings.IsGeneralAutofillEnabled=false;
            core.PermissionRequested+=(s,e)=>{e.State=CoreWebView2PermissionState.Deny;};
            core.NavigationStarting+=(s,e)=>{if(!IsLocal(e.Uri)){e.Cancel=true; if(e.IsUserInitiated)OpenExternal(e.Uri);}};
            core.NewWindowRequested+=(s,e)=>{e.Handled=true;if(e.IsUserInitiated)OpenExternal(e.Uri);};
            core.DownloadStarting+=(s,e)=>{
                using(var save=new SaveFileDialog()) {
                    save.Title="Save your local export";save.FileName=Path.GetFileName(e.ResultFilePath);
                    save.Filter=save.FileName.EndsWith(".json",StringComparison.OrdinalIgnoreCase)?"Change manifest|*.json":"Decoded save ZIP|*.zip";
                    if(save.ShowDialog(this)!=DialogResult.OK){e.Cancel=true;return;} e.ResultFilePath=save.FileName;e.Handled=true;
                }
            };
            core.NavigationCompleted+=(s,e)=>{if(e.IsSuccess){loaded=true;loading.Visible=false;view.Visible=true;view.BringToFront();if(selfTest){var timer=new System.Windows.Forms.Timer();timer.Interval=1200;timer.Tick+=(ts,te)=>{timer.Stop();timer.Dispose();Close();};timer.Start();}}};
            core.Navigate(address+"/");
        } catch(Exception e) {
            Cleanup();loading.Text="The desktop window could not start.\n\n"+e.Message+"\n\nIf WebView2 is missing, install Microsoft's Evergreen WebView2 Runtime.\nThe browser launcher remains available.";
            loading.Font=new Font("Segoe UI",12);loading.Visible=true;
            Log(e.ToString());
            if(selfTest){Environment.ExitCode=1;finished=true;Close();}
        }
    }

    bool IsLocal(string value) { Uri u;return Uri.TryCreate(value,UriKind.Absolute,out u)&&u.Scheme=="http"&&u.Host=="127.0.0.1"&&u.Port==port; }
    void OpenExternal(string value) {
        Uri u;if(!Uri.TryCreate(value,UriKind.Absolute,out u)||u.Scheme!="https")return;
        try { Process.Start(new ProcessStartInfo(u.AbsoluteUri){UseShellExecute=true}); } catch(Exception e){Log(e.Message);}
    }

    async void CloseRequested(object sender,FormClosingEventArgs e) {
        if(finished)return;e.Cancel=true;if(closing)return;closing=true;
        try {
            if(view.CoreWebView2!=null) {
                string dirty=await view.CoreWebView2.ExecuteScriptAsync("Boolean(window.storyWorkbenchDirty && window.storyWorkbenchDirty())");
                if(dirty=="true"&&MessageBox.Show(this,"Close without exporting your pending choices? Originals and earlier exports will remain intact.","Unsaved choices",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes){closing=false;return;}
            }
            if(engine!=null&&!engine.HasExited) {
                try { await Task.Run(()=>LocalRequest("/api/desktop/stop",true)); }
                catch(WebException ex) {
                    var response=ex.Response as HttpWebResponse;
                    if(response!=null&&response.StatusCode==HttpStatusCode.Conflict){MessageBox.Show(this,"An export is running. Wait for it to finish, then close the app.","Export in progress");closing=false;return;}
                }
            }
        } catch(Exception ex){Log(ex.Message);}
        finished=true;Close();
    }

    void Cleanup() {
        try{if(view!=null&&!view.IsDisposed)view.Dispose();}catch{}
        try{if(job!=IntPtr.Zero){CloseHandle(job);job=IntPtr.Zero;}}catch{}
        try{if(engine!=null&&!engine.HasExited)engine.Kill();}catch{}
        try{if(engine!=null){engine.Dispose();engine=null;}}catch{}
    }

    [DllImport("dwmapi.dll")]static extern int DwmSetWindowAttribute(IntPtr handle,int attribute,ref int value,int size);
    [DllImport("kernel32.dll")]static extern bool CloseHandle(IntPtr h);
}

internal static class OwnedJob {
    [StructLayout(LayoutKind.Sequential)]struct Basic{public long ProcessTime,JobTime;public uint Flags;public UIntPtr Min,Max;public uint Active;public UIntPtr Affinity;public uint Priority,Scheduling;}
    [StructLayout(LayoutKind.Sequential)]struct Io{public ulong ReadOps,WriteOps,OtherOps,ReadBytes,WriteBytes,OtherBytes;}
    [StructLayout(LayoutKind.Sequential)]struct Extended{public Basic Basic;public Io Io;public UIntPtr ProcessMemory,JobMemory,PeakProcessMemory,PeakJobMemory;}
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode)]static extern IntPtr CreateJobObject(IntPtr security,string name);
    [DllImport("kernel32.dll",SetLastError=true)]static extern bool SetInformationJobObject(IntPtr job,int info,ref Extended value,uint length);
    [DllImport("kernel32.dll",SetLastError=true)]static extern bool AssignProcessToJobObject(IntPtr job,IntPtr process);
    [DllImport("kernel32.dll")]static extern bool CloseHandle(IntPtr h);
    public static IntPtr Attach(Process process){var h=CreateJobObject(IntPtr.Zero,null);var v=new Extended();v.Basic.Flags=0x2000;if(h==IntPtr.Zero||!SetInformationJobObject(h,9,ref v,(uint)Marshal.SizeOf(v))||!AssignProcessToJobObject(h,process.Handle)){if(h!=IntPtr.Zero)CloseHandle(h);throw new Exception("Could not bind the local service to the desktop window.");}return h;}
}
