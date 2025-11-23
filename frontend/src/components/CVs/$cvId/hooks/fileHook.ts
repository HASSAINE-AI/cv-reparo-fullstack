import { CvsService } from "@/client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export function useCvFiles(cvId: string) {
   return useQuery({
      queryKey: ["cv-files", cvId],
      queryFn: () => CvsService.listCvFilesById({ cvId: cvId }),
    });
  }

export function useCvFileUpload(cvId: string) {
    const queryClient = useQueryClient();
    return useMutation({
      mutationFn: (file: File) =>
        CvsService.uploadCvFile({
          formData: { file: file, cv_id: cvId },
        }),
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: ["cv-files", cvId] });
      },
    });
}



