import { useEffect, useRef } from "react";
import * as d3 from "d3";

const NODE_RADIUS = 20;

export default function LineageGraph({ graph, onNodeClick }) {
  const svgRef = useRef(null);

  useEffect(() => {
    if (!graph || !graph.nodes.length) return;

    const width = svgRef.current.clientWidth;
    const height = svgRef.current.clientHeight;

    d3.select(svgRef.current).selectAll("*").remove();

    const svg = d3.select(svgRef.current)
      .attr("viewBox", [0, 0, width, height])
      .call(d3.zoom().scaleExtent([0.2, 4]).on("zoom", (e) => {
        g.attr("transform", e.transform);
      }));

    const g = svg.append("g");

    // Arrow marker
    svg.append("defs").append("marker")
      .attr("id", "arrow")
      .attr("viewBox", "0 -5 10 10")
      .attr("refX", NODE_RADIUS + 10)
      .attr("refY", 0)
      .attr("markerWidth", 6)
      .attr("markerHeight", 6)
      .attr("orient", "auto")
      .append("path")
      .attr("d", "M0,-5L10,0L0,5")
      .attr("fill", "#aaa");

    const simulation = d3.forceSimulation(graph.nodes)
      .force("link", d3.forceLink(graph.edges).id(d => d.id).distance(120))
      .force("charge", d3.forceManyBody().strength(-400))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide(NODE_RADIUS + 10));

    const link = g.append("g")
      .selectAll("line")
      .data(graph.edges)
      .join("line")
      .attr("stroke", "#ccc")
      .attr("stroke-width", 1.5)
      .attr("marker-end", "url(#arrow)");

    const node = g.append("g")
      .selectAll("g")
      .data(graph.nodes)
      .join("g")
      .attr("cursor", "pointer")
      .on("click", (_, d) => onNodeClick?.(d))
      .call(d3.drag()
        .on("start", (e, d) => { if (!e.active) simulation.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; })
        .on("drag", (e, d) => { d.fx = e.x; d.fy = e.y; })
        .on("end", (e, d) => { if (!e.active) simulation.alphaTarget(0); d.fx = null; d.fy = null; }));

    node.append("circle")
      .attr("r", NODE_RADIUS)
      .attr("fill", d => d.color)
      .attr("stroke", "#fff")
      .attr("stroke-width", 2);

    node.append("text")
      .text(d => d.label[0])
      .attr("text-anchor", "middle")
      .attr("dy", "0.35em")
      .attr("fill", "#fff")
      .attr("font-size", 11)
      .attr("font-weight", "bold");

    node.append("title").text(d => `${d.label}: ${d.name}`);

    const label = g.append("g")
      .selectAll("text")
      .data(graph.nodes)
      .join("text")
      .text(d => d.name.length > 20 ? d.name.slice(0, 18) + "…" : d.name)
      .attr("font-size", 10)
      .attr("text-anchor", "middle")
      .attr("dy", NODE_RADIUS + 14)
      .attr("fill", "#333");

    simulation.on("tick", () => {
      link
        .attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);
      node.attr("transform", d => `translate(${d.x},${d.y})`);
      label.attr("x", d => d.x).attr("y", d => d.y);
    });

    return () => simulation.stop();
  }, [graph]);

  return <svg ref={svgRef} style={{ width: "100%", height: "600px", background: "#fafafa", borderRadius: 8 }} />;
}
