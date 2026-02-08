import json
import subprocess
import os
import platform

# The JSON structure representing the labels for states and transitions
tcp_data = {
    "states": {
        "closed": "CLOSED",
        "listen": "LISTEN",
        "syn_sent": "SYN\\_SENT",
        "syn_rcvd": "SYN\\_RCVD",
        "established": "ESTABLISHED",
        "fin_wait_1": "FIN\\_WAIT\\_1",
        "fin_wait_2": "FIN\\_WAIT\\_2",
        "close_wait": "CLOSE\\_WAIT",
        "closing": "CLOSING",
        "last_ack": "LAST\\_ACK",
        "time_wait": "TIME\\_WAIT"
    },
    "transitions": {
        "passive_open": "Passive open",
        "close": "Close",
        "syn_ack": "SYN/SYN + ACK",
        "send_syn": "Send/SYN",
        "timeout_rst": "Timeout/RST",
        "close_alt": "Close",
        "active_open_syn": "Active open/SYN",
        "syn_syn_ack": "SYN/SYN + ACK",
        "close_fin": "Close/FIN",
        "ack": "ACK",
        "syn_ack_ack": "SYN + ACK/ACK",
        "close_fin_ack": "Close/FIN",
        "fin_ack": "FIN/ACK",
        "ack_fin_wait": "ACK",
        "ack_closing": "ACK",
        "fin_ack_time_wait": "FIN + ACK/ACK",
        "fin_ack_time_fin": "FIN/ACK",
        "ack_final": "ACK",
        "close_fin_last": "Close/FIN",
        "ack_closed": "ACK",
        "timeout_msl": "Timeout after two maximum segment lifetimes (2*MSL)"
    }
}

def generate_latex(data):
    """
    Generates the LaTeX code for the TCP State Machine based on the provided JSON data.
    """
    s = data["states"]
    t = data["transitions"]

    latex_template = r"""\documentclass{article}
\usepackage{tikz}
\usetikzlibrary{calc,backgrounds}
\usepackage[active,tightpage]{preview}
\begin{document}
\begin{preview}
\begin{tikzpicture}[>=latex]
  % Styles for states, and state edges
  \tikzstyle{state} = [draw, very thick, fill=white, rectangle, minimum height=3em, minimum width=7em, node distance=8em, font={\sffamily\bfseries}]
  \tikzstyle{stateEdgePortion} = [black,thick];
  \tikzstyle{stateEdge} = [stateEdgePortion,->];
  \tikzstyle{edgeLabel} = [pos=0.5, text centered, font={\sffamily\small}];

  % Position States
  \node[state, name=closedStart] {@@S_CLOSED@@};
  \node[state, name=listen, below of=closedStart] {@@S_LISTEN@@};
  \node[state, name=synSent, below of=listen, right of=listen, xshift=8em] {@@S_SYN_SENT@@};
  \node[state, name=synRcvd, below of=listen, left of=listen, xshift=-8em] {@@S_SYN_RCVD@@};
  \node[state, name=established, below of=listen, node distance=14em] {@@S_ESTABLISHED@@};
  \node[state, name=finWait1, below of=established, left of=established, node distance=7em, xshift=-9em] {@@S_FIN_WAIT_1@@};
  \node[state, name=finWait2, below of=finWait1] {@@S_FIN_WAIT_2@@};
  \node[state, name=closeWait, below of=established, right of=established, node distance=7em, xshift=9em] {@@S_CLOSE_WAIT@@};
  \node[state, name=closing, below of=established, node distance=14em] {@@S_CLOSING@@};
  \node[state, name=lastAck, below of=closeWait] {@@S_LAST_ACK@@};
  \node[state, name=timeWait, below of=closing] {@@S_TIME_WAIT@@};

  % Connect States via edges
  \draw ($(closedStart.south) + (-.5em,0)$) 
      edge[stateEdge] node[edgeLabel, xshift=-3em]{\emph{@@T_PASSIVE_OPEN@@}} 
      ($(listen.north) + (-.5em,0)$); 
  \draw ($(listen.north) + (.5em,0)$) 
      edge[stateEdge] node[edgeLabel, xshift=2em]{\emph{@@T_CLOSE@@}} 
      ($(closedStart.south) + (.5em,0)$);

  \draw ($(listen.south) + (-1em,0)$) 
      edge[stateEdge, bend left=22.5] node[edgeLabel, xshift=-2em, yshift=1em]{@@T_SYN_ACK@@} 
      ($(synRcvd.east) + (0,1em)$);
  \draw ($(listen.south) + (1em,0)$) 
      edge[stateEdge, bend right=22.5] node[edgeLabel, xshift=1em, yshift=1em]{\emph{@@T_SEND_SYN@@}} 
      ($(synSent.west) + (0,1em)$);

  \draw ($(synRcvd.north) + (.5em,0)$) 
      edge[stateEdge, bend left=45] node[edgeLabel,xshift=-4em]{\emph{@@T_TIMEOUT_RST@@}} 
      ($(closedStart.west) + (0,-.5em)$);

  \draw ($(synSent.north) + (-.5em,0)$) 
      edge[stateEdge, bend right=45] node[edgeLabel,xshift=-1em, yshift=-1em]{\emph{@@T_CLOSE_ALT@@}} 
      ($(closedStart.east) + (0,-.5em)$);
  \draw ($(closedStart.east) + (0,.5em)$) 
      edge[stateEdge, bend left=45] node[edgeLabel,xshift=4em]{\emph{@@T_ACTIVE_OPEN_SYN@@}} 
      ($(synSent.north) + (.5em,0)$);

  \draw (synSent.west) 
      edge[stateEdge] node[edgeLabel, yshift=1em]{@@T_SYN_SYN_ACK@@} 
      (synRcvd.east);
  \draw (synRcvd) 
      edge[stateEdge] node[edgeLabel, xshift=-2.5em]{\emph{@@T_CLOSE_FIN@@}} 
      (finWait1);

  \draw ($(synRcvd.east) + (0,-1em)$) 
      edge[stateEdge, bend left=22.5] node[edgeLabel, xshift=-1em, yshift=-1em]{@@T_ACK@@} 
      ($(established.north) + (-1em,0)$);
  \draw ($(synSent.west) + (0,-1em)$) 
      edge[stateEdge, bend right=22.5] node[edgeLabel, xshift=3em, yshift=-1em]{@@T_SYN_ACK_ACK@@} 
      ($(established.north) + (1em,0)$);

  \draw ($(established.south) + (-1em,0)$) 
      edge[stateEdge, bend left=22.5] node[edgeLabel, xshift=-1em, yshift=1em]{\emph{@@T_CLOSE_FIN_ACK@@}} 
      ($(finWait1.east) + (0,.5em)$);
  \draw ($(established.south) + (1em,0)$) 
      edge[stateEdge, bend right=22.5] node[edgeLabel, xshift=1em, yshift=1em]{@@T_FIN_ACK@@} 
      ($(closeWait.west) + (0,1em)$);

  \draw (finWait1.south) 
      edge[stateEdge] node[edgeLabel, xshift=-2em]{@@T_ACK_FIN_WAIT@@} 
      (finWait2.north);
  \draw ($(finWait1.east) + (0,-.5em)$) 
      edge[stateEdge, bend left=22.5] node[edgeLabel, yshift=1em]{@@T_ACK_CLOSING@@} 
      (closing.north);
  \draw (finWait1.south east) 
      edge[stateEdge] node[edgeLabel, xshift=1em, yshift=2em, text width=3em]{@@T_FIN_ACK_TIME_WAIT@@} 
      (timeWait.north west);

  \draw (finWait2.south) 
      edge[stateEdge, bend right=22.5] node[edgeLabel, xshift=-2em, yshift=-1em]{@@T_FIN_ACK_TIME_FIN@@} 
      (timeWait.west);

  \draw (closing) 
      edge[stateEdge] node[edgeLabel, xshift=-2em]{@@T_ACK_FINAL@@} 
      (timeWait);

  \draw (closeWait) 
      edge[stateEdge] node[edgeLabel,xshift=2.5em]{\emph{@@T_CLOSE_FIN_LAST@@}} 
      (lastAck);

  \coordinate (lastAck2ClosedA) at ($(lastAck.east) + (2em,0)$);
  \coordinate (lastAck2ClosedB) at ($(closedStart.north -| lastAck.east) + (2em,1em)$);
  \coordinate (lastAck2ClosedC) at ($(closedStart.north) + (0.5em,1em)$);
  \draw (lastAck.east) edge[stateEdgePortion] (lastAck2ClosedA);
  \draw (lastAck2ClosedA) edge[stateEdgePortion] node[edgeLabel,xshift=-1.5em, yshift=-4em]{@@T_ACK_CLOSED@@} (lastAck2ClosedB);
  \draw (lastAck2ClosedB) edge[stateEdgePortion] (lastAck2ClosedC);
  \draw (lastAck2ClosedC) edge[stateEdge] ($(closedStart.north) + (0.5em,0)$);

  \coordinate (timeWait2ClosedA) at ($(timeWait.south) + (0,-1em)$);
  \coordinate (timeWait2ClosedB) at ($(timeWait.south -| finWait2.west) + (-2em,-1em)$);
  \coordinate (timeWait2ClosedC) at ($(closedStart.north -| finWait2.west) + (-2em,1em)$);
  \coordinate (timeWait2ClosedD) at ($(closedStart.north) + (-0.5em,1em)$);
  \draw (timeWait.south) edge[stateEdgePortion] (timeWait2ClosedA);
  \draw (timeWait2ClosedA) edge[stateEdgePortion] (timeWait2ClosedB);
  \draw (timeWait2ClosedB) edge[stateEdgePortion] (timeWait2ClosedC);
  \draw (timeWait2ClosedC) edge[stateEdgePortion] 
    node[edgeLabel, text width=12.25em, yshift=1.5em]{\emph{@@T_TIMEOUT_MSL@@}} 
    (timeWait2ClosedD);
  \draw (timeWait2ClosedD) edge[stateEdge] ($(closedStart.north) + (-0.5em,0)$);

  \begin{pgfonlayer}{background}
    \draw [join=round,black,dotted] ($(closeWait.north west) + (-1em, -1em)$) rectangle ($(lastAck.south east) + (1em, 1em)$);
    \draw [join=round,black,dotted] ($(finWait1.north west) + (-1em, -1em)$) rectangle ($(timeWait.south east) + (1em, 1em)$);
  \end{pgfonlayer}
\end{tikzpicture}
\end{preview}
\end{document}
"""
    # Replace states
    for key, value in s.items():
        latex_template = latex_template.replace(f"@@S_{key.upper()}@@", value)
    
    # Replace transitions
    for key, value in t.items():
        latex_template = latex_template.replace(f"@@T_{key.upper()}@@", value)

    return latex_template

def main():
    # 1. Generate LaTeX content
    latex_content = generate_latex(tcp_data)
    
    # 2. Write to .tex file
    tex_filename = "tcp_state_machine.tex"
    pdf_filename = "tcp_state_machine.pdf"
    
    with open(tex_filename, "w") as f:
        f.write(latex_content)
    
    print("-" * 20)
    print(f"Generated {tex_filename}:")
    # print(latex_content)
    print("-" * 20)
    
    # 3. Compile to PDF
    try:
        print("Compiling LaTeX to PDF...")
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", tex_filename], 
            check=True, 
            capture_output=True,
            text=True
        )
        print(f"Successfully generated {pdf_filename}")
    except subprocess.CalledProcessError as e:
        print(f"Error during LaTeX compilation (exit code {e.returncode}):")
        print(e.stdout)
        print(e.stderr)
        return
    except FileNotFoundError:
        print("Error: pdflatex not found. Please ensure TeX Live or MiKTeX is installed.")
        return

    # 4. Open the PDF
    print(f"Opening {pdf_filename}...")
    if platform.system() == "Darwin":       # macOS
        subprocess.run(["open", pdf_filename])
    elif platform.system() == "Windows":    # Windows
        os.startfile(pdf_filename)
    else:                                   # Linux
        subprocess.run(["xdg-open", pdf_filename])

if __name__ == "__main__":
    main()
