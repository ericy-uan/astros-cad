// Exact triangle-mesh distance server (stdin/stdout, binary). Boxes tree on each mesh, one thread.
using System; using System.IO; using System.Collections.Generic;
class M { public double[] t; public int n; public int[] idx; public List<int[]> node = new List<int[]>(); public double[] box;
  // node: {left,right,start,count}; left<0 means leaf
  public M(double[] tri) { t = tri; n = tri.Length / 9; idx = new int[n]; double[] c = new double[n * 3];
    for (int i = 0; i < n; i++) { idx[i] = i; for (int k = 0; k < 3; k++) c[3 * i + k] = (t[9 * i + k] + t[9 * i + 3 + k] + t[9 * i + 6 + k]) / 3; }
    Build(c, 0, n); box = new double[node.Count * 6]; Refit(t, box); }
  int Build(double[] c, int s, int m) { int me = node.Count; node.Add(new int[] { -1, -1, s, m }); if (m <= 3) return me;
    double best = -1; int ax = 0; for (int k = 0; k < 3; k++) { double lo = 1e99, hi = -1e99; for (int i = s; i < s + m; i++) { double v = c[3 * idx[i] + k]; if (v < lo) lo = v; if (v > hi) hi = v; } if (hi - lo > best) { best = hi - lo; ax = k; } }
    int[] tmp = new int[m]; Array.Copy(idx, s, tmp, 0, m);
    double[] key2 = new double[m]; for (int i = 0; i < m; i++) key2[i] = c[3 * tmp[i] + ax]; Array.Sort(key2, tmp); Array.Copy(tmp, 0, idx, s, m);
    int h = m / 2; int l = Build(c, s, h), r = Build(c, s + h, m - h); node[me][0] = l; node[me][1] = r; return me; }
  public void Refit(double[] q, double[] b) { for (int i = node.Count - 1; i >= 0; i--) { int[] d = node[i]; int o = 6 * i;
      if (d[0] < 0) { for (int k = 0; k < 3; k++) { b[o + k] = 1e99; b[o + 3 + k] = -1e99; } for (int j = d[2]; j < d[2] + d[3]; j++) for (int v = 0; v < 9; v++) { double x = q[9 * idx[j] + v]; int k = v % 3; if (x < b[o + k]) b[o + k] = x; if (x > b[o + 3 + k]) b[o + 3 + k] = x; } }
      else for (int k = 0; k < 3; k++) { b[o + k] = Math.Min(b[6 * d[0] + k], b[6 * d[1] + k]); b[o + 3 + k] = Math.Max(b[6 * d[0] + 3 + k], b[6 * d[1] + 3 + k]); } } } }
struct V { public double x, y, z; public V(double a, double b, double c) { x = a; y = b; z = c; } public V(double[] t, int o) { x = t[o]; y = t[o + 1]; z = t[o + 2]; }
  public static V operator +(V a, V b) { return new V(a.x + b.x, a.y + b.y, a.z + b.z); } public static V operator -(V a, V b) { return new V(a.x - b.x, a.y - b.y, a.z - b.z); } public static V operator *(double s, V b) { return new V(s * b.x, s * b.y, s * b.z); }
  public static double operator *(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } public static V X(V a, V b) { return new V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); } }
class P { static double best; static V at; static M A, B; static double[] ta, ba;
  static void Put(double g, V p) { if (g < best) { best = g; at = p; } }
  static double C01(double v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  static void PT(V p, V a, V b, V c) { V u = b - a, v = c - a, n = V.X(u, v), w = p - a; double nn = n * n; if (nn < 1e-20) return; double g = V.X(u, w) * n / nn, h = V.X(w, v) * n / nn; if (g >= 0 && h >= 0 && g + h <= 1) { double s = w * n; Put(s * s / nn, p); } }
  static void SS(V p1, V q1, V p2, V q2) { V d1 = q1 - p1, d2 = q2 - p2, r = p1 - p2; double a = Math.Max(d1 * d1, 1e-20), e = Math.Max(d2 * d2, 1e-20), f = d2 * r, c = d1 * r, b = d1 * d2, den = a * e - b * b; double s = den > 1e-14 * a * e ? C01((b * f - c * e) / den) : 0, t = C01((b * s + f) / e); s = C01((b * t - c) / a); V x = p1 + s * d1, y = p2 + t * d2, k = x - y; Put(k * k, x); }
  static void Cr(V p, V q, V a, V b, V c) { V n = V.X(b - a, c - a); double dp = (p - a) * n, dq = (q - a) * n; if (dp * dq >= 0) return; V x = p + (dp / (dp - dq)) * (q - p); if (V.X(b - a, x - a) * n >= 0 && V.X(c - b, x - b) * n >= 0 && V.X(a - c, x - c) * n >= 0) Put(0, x); }
  static void TT(int i, int j) { V[] a = new V[3], b = new V[3]; for (int k = 0; k < 3; k++) { a[k] = new V(ta, 9 * i + 3 * k); b[k] = new V(B.t, 9 * j + 3 * k); }
    for (int k = 0; k < 3; k++) { PT(a[k], b[0], b[1], b[2]); PT(b[k], a[0], a[1], a[2]); for (int m = 0; m < 3; m++) SS(a[k], a[(k + 1) % 3], b[m], b[(m + 1) % 3]); Cr(a[k], a[(k + 1) % 3], b[0], b[1], b[2]); Cr(b[k], b[(k + 1) % 3], a[0], a[1], a[2]); } }
  static double BB(int i, int j) { double s = 0; for (int k = 0; k < 3; k++) { double g = Math.Max(ba[6 * i + k] - B.box[6 * j + 3 + k], B.box[6 * j + k] - ba[6 * i + 3 + k]); if (g > 0) s += g * g; } return s; }
  static double Sz(double[] b, int i) { return (b[6 * i + 3] - b[6 * i]) + (b[6 * i + 4] - b[6 * i + 1]) + (b[6 * i + 5] - b[6 * i + 2]); }
  static void Go(int i, int j) { if (best == 0) return; int[] a = A.node[i], b = B.node[j]; bool la = a[0] < 0, lb = b[0] < 0;
    if (la && lb) { for (int p = a[2]; p < a[2] + a[3]; p++) for (int q = b[2]; q < b[2] + b[3]; q++) TT(A.idx[p], B.idx[q]); return; }
    int i1 = i, i2 = i, j1 = j, j2 = j; if (lb || (!la && Sz(ba, i) > Sz(B.box, j))) { i1 = a[0]; i2 = a[1]; } else { j1 = b[0]; j2 = b[1]; }
    double d1 = BB(i1, j1), d2 = BB(i2, j2); if (d2 < d1) { int t = i1; i1 = i2; i2 = t; t = j1; j1 = j2; j2 = t; double u = d1; d1 = d2; d2 = u; }
    if (d1 < best) Go(i1, j1); if (d2 < best) Go(i2, j2); }
  static void Main() { BinaryReader r = new BinaryReader(new BufferedStream(Console.OpenStandardInput(), 1 << 20)); BinaryWriter w = new BinaryWriter(Console.OpenStandardOutput()); List<M> ms = new List<M>();
    while (true) { int c; try { c = r.ReadInt32(); } catch (EndOfStreamException) { return; }
      if (c == 1) { int n = r.ReadInt32(); byte[] raw = r.ReadBytes(72 * n); double[] t = new double[9 * n]; Buffer.BlockCopy(raw, 0, t, 0, raw.Length); ms.Add(new M(t)); }
      else { A = ms[r.ReadInt32()]; B = ms[r.ReadInt32()]; double[] m = new double[12]; for (int k = 0; k < 12; k++) m[k] = r.ReadDouble(); double cap = r.ReadDouble();
        ta = new double[A.t.Length]; for (int v = 0; v < ta.Length; v += 3) for (int k = 0; k < 3; k++) ta[v + k] = m[4 * k] * A.t[v] + m[4 * k + 1] * A.t[v + 1] + m[4 * k + 2] * A.t[v + 2] + m[4 * k + 3];
        ba = new double[A.box.Length]; A.Refit(ta, ba); best = cap * cap; at = new V(0, 0, 0); if (BB(0, 0) < best) Go(0, 0);
        w.Write(Math.Sqrt(best)); w.Write(at.x); w.Write(at.y); w.Write(at.z); w.Flush(); } } } }
