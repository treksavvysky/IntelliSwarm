from PyPDF2 import PdfWriter, PdfReader

def extract_pages_to_new_pdf(input_file_path, start_page, end_page, output_file_path):
    """
    Extracts a range of pages from a PDF file and saves them to a new PDF file.

    Parameters:
    - input_file_path (str): The path to the input PDF file.
    - start_page (int): The zero-based index of the first page to extract.
    - end_page (int): The zero-based index of the last page to extract.
    - output_file_path (str): The path where the extracted pages will be saved as a new PDF file.

    Returns:
    None
    """
    # Open the input PDF file
    with open(input_file_path, 'rb') as file:
        reader = PdfReader(file)

        # Create a new PDF writer
        writer = PdfWriter()

        # Add the selected pages to the writer
        for i in range(start_page, end_page + 1):
            writer.add_page(reader.pages[i])

        # Save the extracted pages to the new PDF file
        with open(output_file_path, 'wb') as output:
            writer.write(output)

# Example usage
# extract_pages_to_new_pdf('input.pdf', 0, 2, 'output.pdf')