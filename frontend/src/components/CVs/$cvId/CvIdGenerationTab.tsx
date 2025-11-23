import React, { useState } from "react";
import { useCvFiles, useCvImprove, useCvImproveMarkdown, useCvRead } from "./hooks";
import { CVContext } from "@/client";
import ReactMarkdown from 'react-markdown';
import { Box, Heading, SimpleGrid, Text, Wrap, WrapItem, Badge, Skeleton, Container, Button } from "@chakra-ui/react";



function CvContextDisplay({ context, isLoading }: { context: CVContext | undefined, isLoading: boolean }) {
    if (isLoading) {
        return (
            <Box borderWidth="1px" borderRadius="md" p={4}>
                <Skeleton height="24px" width="240px" mb={4} />
                <SimpleGrid columns={{ base: 1, md: 2 }} rowGap={3} columnGap={6}>
                    {Array.from({ length: 6 }).map((_, i) => (
                        <React.Fragment key={i}>
                            <Box>
                                <Skeleton height="16px" width="140px" />
                            </Box>
                            <Box>
                                <Skeleton height="16px" width="60%" />
                            </Box>
                        </React.Fragment>
                    ))}
                </SimpleGrid>
            </Box>
        );
    }

    const isEmptyString = (value: string | null | undefined) => !value || value.trim().length === 0;
    const isEmptyArray = (arr: string[] | null | undefined) => !arr || arr.length === 0;

    const isContextEmpty = !context || (
        isEmptyString(context.target_role) &&
        isEmptyString(context.company_type) &&
        isEmptyString(context.industry) &&
        isEmptyString(context.experience_level) &&
        isEmptyString(context.preferred_style) &&
        isEmptyString(context.custom_path) &&
        isEmptyArray(context.focus_areas)
    );

    if (isContextEmpty) {
        return (
            <Box borderWidth="1px" borderStyle="dashed" borderRadius="md" p={4}>
                <Heading size="sm" mb={2}>No context available</Heading>
                <Text color="fg.muted">Generate the CV context to see tailored info here.</Text>
            </Box>
        );
    }

    const renderValue = (value: string | null | undefined) => (
        value && value.trim().length > 0 ? value : "—"
    );

    return (
        <Box borderWidth="1px" borderRadius="md" p={4}>

            <Heading size="md" mb={4}>CV Essential Information</Heading>
            <SimpleGrid columns={{ base: 1, md: 2 }} rowGap={3} columnGap={6}>
                <Box>
                    <Text fontWeight="semibold">Target Role</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.target_role)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Company Type</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.company_type)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Industry</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.industry)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Experience Level</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.experience_level)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Preferred Style</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.preferred_style)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Custom Path</Text>
                </Box>
                <Box>
                    <Text>{renderValue(context?.custom_path)}</Text>
                </Box>

                <Box>
                    <Text fontWeight="semibold">Focus Areas</Text>
                </Box>
                <Box>
                    {Array.isArray(context?.focus_areas) && context!.focus_areas!.length > 0 ? (
                        <Wrap>
                            {context!.focus_areas!.map((area, idx) => (
                                <WrapItem key={`${area}-${idx}`}>
                                    <Badge colorScheme="blue">{area}</Badge>
                                </WrapItem>
                            ))}
                        </Wrap>
                    ) : (
                        <Text>—</Text>
                    )}
                </Box>
            </SimpleGrid>
        </Box>
    );
}

function GeneratedCvDisplay({ markdown, isLoading }: { markdown: string, isLoading: boolean }) {
    if (isLoading) {
        return (
            <Box borderWidth="1px" borderRadius="md" p={4}>
                <Skeleton height="24px"  mb={4} />
                <Skeleton height="24px"  mb={4} />
                <Skeleton height="24px"  mb={4} />
                <Skeleton height="24px"  mb={4} />
                <Skeleton height="24px"  mb={4} />
            </Box>
        );
    }
    return (
        <Box borderWidth="1px" borderRadius="md" p={4}>
        <ReactMarkdown>{markdown}</ReactMarkdown>
        </Box>
    );
}

function CvIdGenerationTab({ cvId }: { cvId: string }) {
    const { data: cv } = useCvRead(cvId);
    const { data: cvContext, isLoading: isLoadingContext } = useCvImprove(cvId);
    const { data: files } = useCvFiles(cvId);
    const { mutate: improveCvMarkdown, isPending: isLoadingMarkdown } = useCvImproveMarkdown(cvId);
    const [markdown, setMarkdown] = useState<string>("");
    const handleGenerateImprovedCv = () => {
        if (!files || files.length === 0) {
            return;
        }
        improveCvMarkdown({
            file_name: files[0].name as string,
            cv_context: cvContext
        }, {
            onSuccess: (data) => {
                setMarkdown(data);
            }
        });
    };




    return (<Container display="flex" flexDirection="column" gap={4}>
        <Box className="border-2 border-gray-300" mb={"10"}>
            <Heading size="md" mb={4}>CV Content</Heading>
            <Text>
                {cv?.content}
            </Text>
        </Box>
        <CvContextDisplay context={cvContext} isLoading={isLoadingContext} />
        <Button onClick={handleGenerateImprovedCv}>Generate improved CV</Button>
        <GeneratedCvDisplay markdown={markdown} isLoading={isLoadingMarkdown} />
    </Container>);
}

export default CvIdGenerationTab;