import pandas as pd

def make_relative_z_csv(input_path, output_path):
    df = pd.read_csv(input_path)
    
    # Nollställ alla z-koefficienter
    z_cols = [c for c in df.columns if c.startswith('z^')]
    df[z_cols] = 0.0
    
    df.to_csv(output_path, index=False)
    print(f"Sparad: {output_path}")

make_relative_z_csv(
    "/ws/src/search/search/data/u_turn_traj.csv",
    "/ws/src/search/search/data/u_turn_traj_relative.csv"
)