import React from "react";
import {
  Badge,
  Box,
  Button,
  Card as ChakraCard,
  Tooltip as ChakraTooltip,
  Container,
  Editable,
  FileUpload,
  Flex,
  Heading,
  HStack,
  Icon,
  IconButton,
  Separator,
  Text,
  VStack,
} from "@chakra-ui/react";
import { useNavigate } from "@tanstack/react-router";
import {
  FiArchive,
  FiArrowLeft,
  FiCode,
  FiDownload,
  FiEdit,
  FiFile,
  FiFileText,
  FiImage,
  FiMusic,
  FiTrash2,
  FiVideo,
} from "react-icons/fi";

import { LuUpload } from "react-icons/lu";

import { useEffect, useState } from "react";
import { useCvFiles, useCvFileUpload, useCvRead, useCvUpdate } from "./hooks";
import { CvPublicWithUser } from "@/client";



function CvFileUpload( { cvId } : { cvId: string }) {

    const { mutate: uploadCvFile } = useCvFileUpload(cvId);
  
    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) {
        uploadCvFile(file);
      }
    };
    return (
      <FileUpload.Root maxW="full" alignItems="stretch" maxFiles={10}>
        <FileUpload.HiddenInput onChange={handleFileChange} />
        <FileUpload.Dropzone>
          <Icon size="md" color="fg.muted">
            <LuUpload />
          </Icon>
          <FileUpload.DropzoneContent>
            <Box>Drag and drop files here</Box>
            <Box color="fg.muted">.png, .jpg up to 5MB</Box>
          </FileUpload.DropzoneContent>
        </FileUpload.Dropzone>
      </FileUpload.Root>
    );
}
  
function CvDetailContent({ cv }: { cv: CvPublicWithUser }) {
    const [isEditing, setIsEditing] = useState(false);
    const [value, setValue] = useState(cv.content || "No description provided");
    const { mutate: updateCv } = useCvUpdate(cv.id);
  
    useEffect(() => {
      if (!isEditing && value !== cv.content) {
        updateCv({
          ...cv,
          content: value,
        });
      }
    }, [isEditing, value]);
  
    return (
      <Box w="full">
        <Heading size="md" mb={3}>
          Target Profile
        </Heading>
        <Editable.Root
          value={value}
          onValueChange={({ value }) => {
            setValue(value);
          }}
          onEditChange={({ edit }) => {
            setIsEditing(edit);
          }}
        >
          <Editable.Preview />
          <Editable.Textarea boxSize="md" />
        </Editable.Root>
      </Box>
    );
  }
  
  function getFileIcon(fileName: string) {
    const extension = fileName.split(".").pop()?.toLowerCase();
  
    switch (extension) {
      case "jpg":
      case "jpeg":
      case "png":
      case "gif":
      case "bmp":
      case "svg":
      case "webp":
        return FiImage;
      case "pdf":
      case "doc":
      case "docx":
      case "txt":
      case "rtf":
        return FiFileText;
      case "zip":
      case "rar":
      case "7z":
      case "tar":
      case "gz":
        return FiArchive;
      case "mp4":
      case "avi":
      case "mov":
      case "wmv":
      case "flv":
        return FiVideo;
      case "mp3":
      case "wav":
      case "flac":
      case "aac":
        return FiMusic;
      case "js":
      case "ts":
      case "jsx":
      case "tsx":
      case "html":
      case "css":
      case "py":
      case "java":
      case "cpp":
      case "c":
        return FiCode;
      default:
        return FiFile;
    }
  }
  
  function formatFileSize(bytes: number): string {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  }
  
  function downloadFile(fileName: string) {
    // Create a temporary anchor element to trigger download
    const link = document.createElement("a");
    link.href = `/api/v1/cvs/files/${encodeURIComponent(fileName)}/download`;
    link.download = fileName;
    link.target = "_blank";
  
    // Add the link to the DOM temporarily
    document.body.appendChild(link);
  
    // Trigger the download
    link.click();
  
    // Clean up
    document.body.removeChild(link);
  }
  
  function CvFiles( { cvId } : { cvId: string }) {
    const { data: files } = useCvFiles(cvId);
  
    if (!files || files.length === 0) {
      return (
        <Box>
          <Heading size="md" mb={3}>
            Files
          </Heading>
          <Text color="fg.muted">No files uploaded yet.</Text>
        </Box>
      );
    }
  
    return (
      <Box>
        <Heading size="md" mb={3}>
          Files ({files.length})
        </Heading>
        <VStack gap={3} align="stretch">
          {files.map((file) => {
            const fileName = file?.name as string;
            const fileSize = file?.size as number;
            const lastModified = file?.last_modified as string;
            const FileIcon = getFileIcon(fileName);
  
            return (
              <ChakraCard.Root key={fileName} variant="outline" size="sm">
                <ChakraCard.Body>
                  <HStack justify="space-between" align="center">
                    <HStack gap={3} flex={1}>
                      <Icon as={FileIcon} size="md" color="fg.muted" />
                      <Box flex={1} minW={0}>
                        <Text fontWeight="medium" truncate maxW="sm">
                          {fileName}
                        </Text>
                        <HStack gap={2} color="fg.muted" fontSize="sm">
                          <Text>{formatFileSize(fileSize)}</Text>
                          {lastModified && (
                            <Text>
                              {new Date(lastModified).toLocaleDateString()}
                            </Text>
                          )}
                        </HStack>
                      </Box>
                    </HStack>
                    <HStack gap={1}>
                      <ChakraTooltip.Root>
                        <ChakraTooltip.Trigger asChild>
                          <IconButton
                            aria-label="Download file"
                            size="sm"
                            variant="ghost"
                            onClick={() => {
                              downloadFile(fileName);
                            }}
                          >
                            <FiDownload />
                          </IconButton>
                        </ChakraTooltip.Trigger>
                        <ChakraTooltip.Positioner>
                          <ChakraTooltip.Content>
                            Download file
                          </ChakraTooltip.Content>
                        </ChakraTooltip.Positioner>
                      </ChakraTooltip.Root>
                      <ChakraTooltip.Root>
                        <ChakraTooltip.Trigger asChild>
                          <IconButton
                            aria-label="Delete file"
                            size="sm"
                            variant="ghost"
                            colorScheme="red"
                            onClick={() => {
                              // TODO: Implement delete functionality
                              console.log("Delete:", fileName);
                            }}
                          >
                            <FiTrash2 />
                          </IconButton>
                        </ChakraTooltip.Trigger>
                        <ChakraTooltip.Positioner>
                          <ChakraTooltip.Content>
                            Delete file
                          </ChakraTooltip.Content>
                        </ChakraTooltip.Positioner>
                      </ChakraTooltip.Root>
                    </HStack>
                  </HStack>
                </ChakraCard.Body>
              </ChakraCard.Root>
            );
          })}
        </VStack>
      </Box>
    );
  }
  
  function CvIdConfigTab( { cvId } : { cvId: string }) {
    const navigate = useNavigate({ from: "/cvs/$cvId" });
  
    const {
      data: cv,
      isLoading,
      error,
    } = useCvRead(cvId);
  
    if (isLoading) {
      return (
        <Container maxW="full">
          <Text>Loading...</Text>
        </Container>
      );
    }
  
    if (error || !cv) {
      return (
        <Container maxW="full">
          <VStack gap={4} pt={12}>
            <Heading size="lg">CV Not Found</Heading>
            <Text>
              The CV you're looking for doesn't exist or you don't have access to
              it.
            </Text>
            <Button onClick={() => navigate({ to: "/cvs" })}>Back to CVs</Button>
          </VStack>
        </Container>
      );
    }
  
    return (
      <Container maxW="full">
        <Flex alignItems="center" gap={4} pt={12} mb={6}>
          <Button variant="ghost" onClick={() => navigate({ to: "/cvs" })}>
            <FiArrowLeft />
            Back
          </Button>
          <Heading size="lg">{cv.name}</Heading>
        </Flex>
  
        <VStack gap={6} align="stretch">
          <Box>
            <Heading size="md" mb={3}>
              Description
            </Heading>
            <Text color={cv.description ? "inherit" : "gray.500"}>
              {cv.description || "No description provided"}
            </Text>
          </Box>
  
          <Separator />
  
          <CvDetailContent cv={cv} />
  
          <Separator />
  
          <Box>
            <Heading size="md" mb={3}>
              Details
            </Heading>
            <VStack gap={2} align="stretch">
              <Flex justify="space-between">
                <Text fontWeight="medium">ID:</Text>
                <Badge variant="outline">{cv.id}</Badge>
              </Flex>
              <Flex justify="space-between">
                <Text fontWeight="medium">Owner:</Text>
                <Badge variant="outline">{cv.user.full_name}</Badge>
              </Flex>
            </VStack>
          </Box>
          <Box>
            <CvFileUpload cvId={cvId} />
          </Box>
          <Box>
            <CvFiles cvId={cvId} />
          </Box>
  
          <Flex gap={3} justify="flex-end">
            <Button
              onClick={() =>
                navigate({
                  to: "/cvs",
                  search: { editCv: cvId },
                })
              }
            >
              <FiEdit />
              Edit CV
            </Button>
            <Button
              colorScheme="red"
              variant="outline"
              onClick={() =>
                navigate({
                  to: "/cvs",
                  search: { deleteCv: cvId },
                })
              }
            >
              <FiTrash2 />
              Delete CV
            </Button>
          </Flex>
        </VStack>
      </Container>
    );
  }


export default CvIdConfigTab;