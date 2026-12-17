param([string]$Sortie)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type 'using System.Runtime.InteropServices; public class Dpi { [DllImport("shcore.dll")] public static extern int SetProcessDpiAwareness(int v); }'
[void][Dpi]::SetProcessDpiAwareness(2)
$z = [System.Windows.Forms.SystemInformation]::VirtualScreen
$image = New-Object System.Drawing.Bitmap $z.Width, $z.Height
$g = [System.Drawing.Graphics]::FromImage($image)
$g.CopyFromScreen($z.Left, $z.Top, 0, 0, $image.Size)
$petite = New-Object System.Drawing.Bitmap $image, ([int]($z.Width / 3)), ([int]($z.Height / 3))
$petite.Save($Sortie, [System.Drawing.Imaging.ImageFormat]::Png)
"$($z.Left),$($z.Top) $($z.Width)x$($z.Height)"
