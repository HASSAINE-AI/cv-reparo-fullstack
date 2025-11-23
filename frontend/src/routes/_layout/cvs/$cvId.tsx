import {
  Tabs,
} from "@chakra-ui/react";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import {  LuSquareCheck, LuUser } from "react-icons/lu";

import CvIdConfigTab from "@/components/CVs/$cvId/CvIdConfigTab";
import CvIdGenerationTab from "@/components/CVs/$cvId/CvIdGenerationTab";

export const Route = createFileRoute("/_layout/cvs/$cvId")({
  component: CvDetail,
});



function CvDetail() {
  const { cvId } = Route.useParams();
  const navigate = useNavigate({ from: Route.fullPath });

  return (<Tabs.Root defaultValue="config">
  <Tabs.List>
    <Tabs.Trigger value="config">
      <LuUser />
      Configuration
    </Tabs.Trigger>
    <Tabs.Trigger value="generate">
      <LuSquareCheck />
      Generation
    </Tabs.Trigger>

  </Tabs.List>
  <Tabs.Content value="config">
    <CvIdConfigTab cvId={cvId} />
  </Tabs.Content>
  <Tabs.Content value="generate">
    <CvIdGenerationTab cvId={cvId} />
  </Tabs.Content>
</Tabs.Root>)
}

export default CvDetail;
