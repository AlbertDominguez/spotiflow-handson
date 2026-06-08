import napari
import imaris_ims_file_reader.ims as ims
import argparse
import tifffile

from pathlib import Path
from spotiflow.utils import read_coords_csv3d

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Visualize an image file with detected spots using napari.")
    parser.add_argument("-if", "--image-file", type=Path, required=True, help="Path to the image file (.ims, .tif)")
    parser.add_argument("-sd", "--spots-dir", type=Path, required=True, help="Path to the directory containing spots files")
    parser.add_argument("--channel", type=int, default=0, help="Channel index to visualize (default: 0)")
    args = parser.parse_args()

    if args.image_file.exists():
        if args.image_file.suffix == ".ims":
            f = ims(args.image_file)
            image_data = f[0,args.channel]
        elif args.image_file.suffix in (".tif", ".tiff"):
            # assumes tif is ZCYX
            image_data = tifffile.imread(args.image_file).transpose(1,0,2,3)[args.channel]
    else:
        image_data = None
        print("Image file does not exist.")

    spots_data = None
    spots_file = args.spots_dir / f"{args.image_file.stem}_channel{args.channel}.csv"
    if spots_file.exists():
        spots_data = read_coords_csv3d(spots_file)
    else:
        print("No spots files found.")

    if image_data is not None or spots_data is not None:
        viewer = napari.Viewer()
        if image_data is not None:
            viewer.add_image(image_data, name="Image", colormap="gray")
        if spots_data is not None:
            viewer.add_points(spots_data, name="Spots", size=8, symbol="ring", face_color=[1.0, 0.5, 0.2], border_color=[1.0, 0.5, 0.2], out_of_slice_display=True)
        napari.run()
