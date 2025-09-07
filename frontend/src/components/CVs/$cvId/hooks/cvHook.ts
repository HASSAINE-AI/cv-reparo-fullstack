import { CvsService, CvUpdate, ImproveMarkdownBody } from "@/client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export function useCvUpdate(cvId: string) {
    const queryClient = useQueryClient();
    return useMutation({
      mutationFn: (cv: CvUpdate) =>
        CvsService.updateCv({ id: cvId, requestBody: cv }),
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: ["cv", cvId] });
        queryClient.invalidateQueries({ queryKey: ["cv-context", cvId] });
      },
    });
}

export function useCvRead(cvId: string) {
    return useQuery({
        queryKey: ["cv", cvId],
        queryFn: () => CvsService.readCv({ id: cvId }),
    });
}


export function useCvImprove(cvId: string) {
    return useQuery({
        queryKey: ["cv-context", cvId],
        queryFn: () => CvsService.improveCv({ cvId: cvId }),
    });
}

export function useCvImproveMarkdown(cvId: string) {
    return useMutation({
        mutationFn: (cv: ImproveMarkdownBody) =>
            CvsService.improveCvMarkdown({ cvId: cvId, requestBody: cv }),
    });
}